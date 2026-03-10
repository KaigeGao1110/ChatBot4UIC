import os
import re
import json
import fitz  # PyMuPDF
import google.generativeai as genai
from pathlib import Path
from tqdm import tqdm

# ----------------------------
# 配置
# ----------------------------
INPUT_DIR = Path("input_files")
CHUNK_OUTPUT_DIR = Path("output_chunks")
CHUNK_OUTPUT_DIR.mkdir(exist_ok=True)

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# ----------------------------
# 辅助函数
# ----------------------------

def save_chunks(file_stem, chunks):
    output_file = CHUNK_OUTPUT_DIR / f"{file_stem}_chunks.jsonl"
    with open(output_file, "w", encoding="utf-8") as f:
        for chunk in chunks:
            json.dump({"content": chunk}, f, ensure_ascii=False)
            f.write("\n")


def mark_processed(file_path):
    processed_path = file_path.with_suffix(file_path.suffix + ".process")
    processed_path.touch()


def already_processed(file_path):
    processed_path = file_path.with_suffix(file_path.suffix + ".process")
    return processed_path.exists()



def read_file_content(file_path):
    try:
        if file_path.suffix.lower() == ".pdf":
            text = ""
            doc = fitz.open(file_path)
            for page in doc:
                text += page.get_text()
            return text
        else:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
    except Exception as e:
        print(f"⚠️ 读取{file_path.name}失败: {e}")
        return ""


def smart_chunk_text(text, max_tokens=300):
    model = genai.GenerativeModel("gemini-2.5-flash")
    prompt = f'''
请根据以下文本内容，进行智能分段（chunk）：
- 每段控制在{max_tokens}字以内。
- 保持语义连贯，不要打断句子。
- 返回一个纯文本列表，每个元素是一个chunk。

文本如下：
"""{text}"""
'''
    response = model.generate_content(prompt)
    chunks = response.text.strip().split("\n")
    chunks = [chunk.strip("- ").strip() for chunk in chunks if chunk.strip()]
    return chunks

# ----------------------------
# 主程序
# ----------------------------

if __name__ == "__main__":
    print("🚀 开始智能Chunk处理 (支持任意文件)...")

    for file_path in INPUT_DIR.glob("**/*"):
        if file_path.is_dir():
            continue

        if already_processed(file_path):
            print(f"✅ 已有.process，跳过源文件: {file_path.name}")
            continue

        try:
            text = read_file_content(file_path)
            if not text.strip():
                print(f"⚠️ 文件内容为空，跳过: {file_path.name}")
                continue

            chunks = smart_chunk_text(text)
            save_chunks(file_path.stem, chunks)
            mark_processed(file_path)
            print(f"🎯 完成: {file_path.name}，共{len(chunks)}个chunk")
        except Exception as e:
            print(f"❌ 处理{file_path.name}失败: {e}")

    print("🎉 全部处理完成！")