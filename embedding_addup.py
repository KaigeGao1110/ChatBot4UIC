
import os
import json
import faiss
import numpy as np
from tqdm import tqdm
from pathlib import Path
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# ----------------------------
# 配置
# ----------------------------
CHUNK_DIR = Path("output_chunks")
META_FILE = Path("output/chunk_metadata.txt")
FAISS_INDEX_FILE = Path("output/faiss_index.idx")

EMBEDDING_MODEL_NAME = "sentence-transformers/all-MPNET-base-v2"
COSINE_THRESHOLD = 0.98  # 相似度大于这个就认为是重复

embedding_model = SentenceTransformer(EMBEDDING_MODEL_NAME)

# ----------------------------
# 辅助函数
# ----------------------------

def load_existing_chunks(meta_file):
    if not meta_file.exists():
        return [], np.empty((0, 384), dtype='float32')  # 384是all-MPNET的输出维度
    with open(meta_file, "r", encoding="utf-8") as f:
        chunks = [line.strip() for line in f if line.strip()]
    embeddings = embedding_model.encode(chunks, convert_to_numpy=True, normalize_embeddings=True)
    return chunks, embeddings


def save_chunk_metadata(new_chunks):
    with open(META_FILE, "a", encoding="utf-8") as f:
        for chunk in new_chunks:
            f.write(chunk + "\n")


def load_or_create_faiss(dim):
    if FAISS_INDEX_FILE.exists():
        return faiss.read_index(str(FAISS_INDEX_FILE))
    else:
        return faiss.IndexFlatIP(dim)

# ----------------------------
# 主程序
# ----------------------------

if __name__ == "__main__":
    print("🚀 开始增量嵌入 + 去重处理...")

    existing_chunks, existing_embeddings = load_existing_chunks(META_FILE)
    existing_chunk_set = set(existing_chunks)

    print(f"🔹 已有chunk数量: {len(existing_chunks)}")

    index = load_or_create_faiss(384)

    new_texts = []
    new_embeddings = []

    for chunk_file in CHUNK_DIR.glob("*.jsonl"):
        print(f"📄 处理 {chunk_file.name}...")
        with open(chunk_file, "r", encoding="utf-8") as f:
            for line in f:
                try:
                    obj = json.loads(line)
                    text = obj.get("content", "").strip()
                    if not text or text in existing_chunk_set:
                        continue  # 完全重复，跳过
                    vec = embedding_model.encode([text], convert_to_numpy=True, normalize_embeddings=True)[0]

                    if existing_embeddings.shape[0] > 0:
                        sims = cosine_similarity([vec], existing_embeddings)[0]
                        if np.max(sims) >= COSINE_THRESHOLD:
                            continue  # 相似度高于阈值，认为是重复，跳过

                    new_texts.append(text)
                    new_embeddings.append(vec)

                except Exception as e:
                    print(f"⚠️ 解析 {chunk_file.name} 出错: {e}")

    if new_texts:
        print(f"✅ 新增chunk数量: {len(new_texts)}")
        save_chunk_metadata(new_texts)
        new_embeddings = np.vstack(new_embeddings)
        index.add(new_embeddings)
        faiss.write_index(index, str(FAISS_INDEX_FILE))
        print("🎯 FAISS索引已更新！")
    else:
        print("🔵 没有新增有效chunk，无需更新索引。")

    print("🎉 处理完成！")
