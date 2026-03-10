import os
import faiss
from sentence_transformers import SentenceTransformer
import numpy as np

embedding_model = SentenceTransformer('sentence-transformers/all-MPNET-base-v2')

def load_chunks(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = [line.strip() for line in f.readlines() if line.strip()]
    return lines

def embed_chunks(chunks):
    embeddings = embedding_model.encode(chunks, convert_to_numpy=True, show_progress_bar=True)
    return embeddings

def load_or_create_faiss(index_file, dim):
    if os.path.exists(index_file):
        index = faiss.read_index(index_file)
        print(f"Loaded existing FAISS index: {index_file}")
    else:
        index = faiss.IndexFlatL2(dim)
        print(f"Created new FAISS index.")
    return index

def save_index(index, index_file):
    faiss.write_index(index, index_file)
    print(f"FAISS index saved to {index_file}")

def append_metadata(chunks, metadata_file):
    with open(metadata_file, 'a', encoding='utf-8') as f:  # append mode
        for c in chunks:
            f.write(c + '\n')
    print(f"Metadata updated at {metadata_file}")

def run_incremental_indexing(chunk_file, index_file, metadata_file):
    chunks = load_chunks(chunk_file)
    embeddings = embed_chunks(chunks)
    dim = embeddings.shape[1]

    index = load_or_create_faiss(index_file, dim)
    index.add(embeddings)
    save_index(index, index_file)
    append_metadata(chunks, metadata_file)

    print(f"Successfully added {len(chunks)} new chunks!")

if __name__ == "__main__":
    chunk_file = "proposition_chunks_gemini.txt"  # or your new chunk file
    index_file = "faiss_index.idx"
    metadata_file = "chunk_metadata.txt"

    run_incremental_indexing(chunk_file, index_file, metadata_file)