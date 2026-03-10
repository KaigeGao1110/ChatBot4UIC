import os
import asyncio
import hashlib
import json
from pathlib import Path
import google.generativeai as genai
from tqdm import tqdm

# Gemini configuration
GEMINI_MODEL = "gemini-2.5-flash-preview-04-17"
CACHE_FILE = Path(".gemini_chunk_cache.json")
SAVE_EVERY = 10  # save cache every N paragraphs

API_KEY = os.getenv("GOOGLE_API_KEY")
if not API_KEY:
    raise RuntimeError("GOOGLE_API_KEY environment variable is not set.")

genai.configure(api_key=API_KEY)
model = genai.GenerativeModel(GEMINI_MODEL)

# 加载缓存
if CACHE_FILE.exists():
    cache = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
else:
    cache = {}

# 生成唯一 key
def get_cache_key(text: str):
    return hashlib.sha1(text.encode()).hexdigest()

# 异步调用 Gemini
async def chunk_one(text):
    key = get_cache_key(text)
    if key in cache:
        return cache[key]
    prompt = f"""
Please split the following text into clear, standalone propositions.
Each proposition should be self-contained, precise, and not rely on previous context.

Text:
{text}

Number each proposition and output in English.
"""
    try:
        response = await asyncio.to_thread(model.generate_content, prompt)
        result = response.text.strip()
        cache[key] = result
        return result
    except Exception as e:
        return f"[ERROR] {str(e)}"

# 主处理函数（含定时保存）
async def chunk_all(paragraphs):
    results = []
    for i, p in enumerate(tqdm(paragraphs, desc="Gemini batching")):
        out = await chunk_one(p)
        results.append(out)
        if i > 0 and i % SAVE_EVERY == 0:
            CACHE_FILE.write_text(json.dumps(cache, indent=2, ensure_ascii=False), encoding="utf-8")
    CACHE_FILE.write_text(json.dumps(cache, indent=2, ensure_ascii=False), encoding="utf-8")
    return results

# 示例调用（可替换）
if __name__ == "__main__":
    test_paragraphs = [
        "UIC offers over 100 undergraduate programs including biology, engineering, and architecture.",
        "Students must submit their applications before March 1 to be considered for the fall semester.",
    ]
    final = asyncio.run(chunk_all(test_paragraphs))
    print("\n--- Chunked Output ---")
    for i, r in enumerate(final):
        print(f"\n[{i+1}]\n{r}")
