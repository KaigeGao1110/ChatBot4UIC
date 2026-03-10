import os
import re
import faiss
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer
from rank_bm25 import BM25Okapi
import google.generativeai as genai

# ----------------------------
# Initialize modules
# ----------------------------
embedding_model = SentenceTransformer('sentence-transformers/all-MPNET-base-v2')

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

BASE_DIR = Path(__file__).resolve().parent
output_dir = BASE_DIR / "output"
index_file = output_dir / "faiss_index.idx"
metadata_file = output_dir / "chunk_metadata.txt"

# ----------------------------
# Basic functions
# ----------------------------

def load_faiss_index(index_file, metadata_file):
    index = faiss.read_index(str(index_file))
    with open(metadata_file, 'r', encoding='utf-8') as f:
        chunks = [line.strip() for line in f.readlines() if line.strip()]
    return index, chunks

def embed_query(query):
    return embedding_model.encode([query], convert_to_numpy=True)

def dense_search(index, query_vector, top_k=20):
    D, I = index.search(query_vector, top_k)
    return I[0]

def bm25_rerank(query, candidate_chunks, top_n=5):
    tokenized_chunks = [chunk.split() for chunk in candidate_chunks]
    bm25 = BM25Okapi(tokenized_chunks)
    tokenized_query = query.split()
    scores = bm25.get_scores(tokenized_query)
    ranked_indices = np.argsort(scores)[::-1][:top_n]
    return [candidate_chunks[i] for i in ranked_indices]

def retrieve_with_dense_and_bm25(query, index_file, metadata_file, top_k_dense=20, top_n_rerank=5):
    index, chunks = load_faiss_index(index_file, metadata_file)
    query_vec = embed_query(query)
    dense_results_idx = dense_search(index, query_vec, top_k=top_k_dense)
    dense_candidates = [chunks[i] for i in dense_results_idx]
    final_results = bm25_rerank(query, dense_candidates, top_n=top_n_rerank)
    return final_results

# ----------------------------
# Multi-turn conversation + RAG module
# ----------------------------

def generate_answer_with_history(query, context_chunks, chat_history):
    history_text = "\n".join([f"{role}: {content}" for role, content in chat_history])
    context = "\n\n".join(context_chunks)
    prompt = f"You are a helpful assistant.\n\nPrevious conversation:\n{history_text}\n\nContext:\n{context}\n\nQuestion: {query}\n\nAnswer:"
    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)
    return response.text.strip()

# ----------------------------
# GPA module (Gemini version)
# ----------------------------

def has_grade_info_smart(user_input):
    """
    First use regex to check, if not found, then use Gemini to detect.
    """
    pattern = r"(A|B|C|D|F)[\s:]*\d+"
    if re.search(pattern, user_input.upper()):
        return True

    model = genai.GenerativeModel("gemini-2.5-flash")
    prompt = f'''
You are an intelligent assistant.

Please determine if the user's input contains information about [grades (A/B/C/D/F) and corresponding total hours].

- If yes, reply: YES
- If no, reply: NO

Please **only reply YES or NO without any extra explanation**.

User input:
"""{user_input}"""
'''

    response = model.generate_content(prompt)
    decision_text = response.text.strip().upper()

    if "YES" in decision_text[:10]:
        return True
    elif "NO" in decision_text[:10]:
        return False
    else:
        return False

def handle_gpa_query_with_gemini(user_input):
    model = genai.GenerativeModel("gemini-2.5-pro")
    prompt = f'''
You are a GPA calculation assistant.

Based on the user's input, extract each grade (A, B, C, D, F) and its corresponding total hours, then calculate GPA according to the following rules:

- A = 4
- B = 3
- C = 2
- D = 1
- F = 0

Calculation:
1. Grade Weight × Total Hours for each grade
2. Sum all points to get Total Points
3. GPA = Total Points ÷ Total Hours

Please return:
GPA: <number>
Explanation: <brief explanation>

Note: Only consider grades A, B, C, D, F. Ignore others.

User input:
"""{user_input}"""
'''

    response = model.generate_content(prompt)
    return response.text.strip()

# ----------------------------
# Main program
# ----------------------------

if __name__ == "__main__":
    chat_history = []
    print("Welcome to the Multi-turn RAG-GPA Assistant! Please enter your question (press Enter to exit):")

    while True:
        query = input("\nYou: ")
        if not query.strip():
            print("Exiting program, thank you!")
            break

        if has_grade_info_smart(query):
            answer = handle_gpa_query_with_gemini(query)
        else:
            results = retrieve_with_dense_and_bm25(query, index_file, metadata_file)
            answer = generate_answer_with_history(query, results, chat_history)

        print(f"\nAssistant: {answer}")

        chat_history.append(("User", query))
        chat_history.append(("Bot", answer))