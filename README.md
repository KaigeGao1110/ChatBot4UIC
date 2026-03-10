## UIC Admissions RAG ChatBot & GPA Assistant

This project is a **Retrieval-Augmented Generation (RAG) chatbot** for the University of Illinois Chicago (UIC) admissions and academic information, combined with a **GPA assistant**. It showcases:

- Web scraping and PDF text extraction for building a domain knowledge base
- Document chunking and proposition extraction using Google Gemini
- Dense retrieval with Sentence Transformers + FAISS, re-ranked with BM25
- Multi-turn chat powered by Gemini
- Smart GPA detection and calculation with LLM assistance
- A simple Streamlit web UI as a demo frontend

### Main Components

- **Data collection**
  - Scrape UIC admissions and related sites into structured JSON
  - Discover and download PDF attachments, extract their text
- **Preprocessing & indexing**
  - Chunk long documents into semantic segments / atomic propositions via Gemini
  - Embed chunks with `sentence-transformers/all-MPNET-base-v2`
  - Build and incrementally update a FAISS index + plain-text metadata
- **RAG chat & GPA assistant**
  - Retrieve relevant chunks with FAISS + BM25
  - Use Gemini to generate answers conditioned on retrieved context and chat history
  - Detect grade input patterns and compute GPA (A–F) through Gemini prompts

### Tech Stack

- **Python 3.10+**
- **LLM:** Google Gemini (via `google-generativeai`)
- **Embeddings:** `sentence-transformers/all-MPNET-base-v2`
- **Vector store:** FAISS
- **Ranking:** BM25 (`rank-bm25`)
- **Web UI:** Streamlit
- **Parsing:** `requests`, `beautifulsoup4`, `PyMuPDF` (`fitz`), `PyPDF2`

### Project Status

The core pipeline and CLI chatbot are implemented in the root Python scripts (e.g. `chatbot.py`, `all_in_one_toFaiss.py`, `gemini_chunk.py`, etc.). The next step is to progressively refactor them into a cleaner package structure, but they are already usable as a technical demo.

### Getting Started

#### 1. Environment setup

```bash
python -m venv .venv
source .venv/Scripts/activate  # on Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Set your Gemini API key:

```bash
$env:GOOGLE_API_KEY = "YOUR_API_KEY_HERE"  # PowerShell
```

Or create a `.env` file (not committed) and load it in your own way.

#### 2. Build or reuse the index

The FAISS index and chunk metadata are produced by the existing scripts:

- Crawl and clean UIC web pages → `uic_knowledge.json` / `uic_knowledge_cleaned.json`
- Discover and parse PDFs → `uic_pdf_links.json`, `uic_pdf_documents.json`
- Chunk documents with Gemini → `output_chunks/*.jsonl`
- Build/update FAISS index → `output/faiss_index.idx`, `output/chunk_metadata.txt`

For a quick demo you can reuse the existing index files in `output/` if they are present, or run the scripts step by step.

#### 3. Run the CLI chatbot

```bash
python chatbot.py
```

You can ask:

- UIC admissions / programs / tuition / deadlines questions
- GPA-style inputs such as: `A: 12 credits, B: 6 credits, C: 3 credits`

The assistant will automatically route between GPA calculation and general RAG answers.

#### 4. Run the Streamlit web UI

```bash
streamlit run web_app.py
```

This starts a minimal but modern chat interface that calls into the same RAG and GPA logic as the CLI version.

### Notes

- Large intermediate files (indexes, caches, raw dumps) are ignored via `.gitignore` and should not be committed.
- For Windows + FAISS you might need a prebuilt wheel; the project assumes `faiss-cpu` from PyPI.

### What This Project Demonstrates

This repository is intended as a portfolio-style project and demonstrates:

- End-to-end RAG pipeline construction on a real domain (UIC)
- Integration of multiple data sources (HTML + PDF)
- Practical Gemini usage for both chunking and reasoning tasks (GPA)
- Combining dense retrieval, lexical ranking, and LLM generation
- Providing both a developer-friendly CLI and a user-friendly web UI

