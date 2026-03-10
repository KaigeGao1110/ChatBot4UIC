# -*- coding: utf-8 -*-
"""
A fully‑integrated pipeline that
1. scans **input_files/** for new PDF / TXT / JSON documents
2. extracts text & splits into paragraphs
3. calls Gemini to chunk each paragraph into atomic propositions (via async)
4. writes the propositions to a temporary chunk file
5. delegates embedding & FAISS‑increment to `embedding_plus.run_incremental_indexing`

Key design points
-----------------
* ZERO duplicated logic – all FAISS / metadata handling lives in embedding_plus.py
* Idempotent: already‑processed source files will be skipped
* Deduplicates identical propositions before embedding
* CLI flag `--input` allows overriding input folder

Dependencies: fitz(PyMuPDF), sentence‑transformers, google‑generativeai, faiss, tqdm
"""

import argparse
import asyncio
import json
import os
import time
from pathlib import Path
from typing import List

import fitz  # PyMuPDF
import google.generativeai as genai
from tqdm import tqdm

from embedding_plus import run_incremental_indexing
from async_chunk import chunk_all  # 并发 chunk 处理

# ----------------------------- configurable paths ----------------------------- #
INPUT_FOLDER = Path("input_files")
TEMP_FOLDER = Path("temp")
OUTPUT_FOLDER = Path("output")

TEMP_CHUNK_FILE = TEMP_FOLDER / "proposition_chunks_temp.txt"
INDEX_FILE = OUTPUT_FOLDER / "faiss_index.idx"
METADATA_FILE = OUTPUT_FOLDER / "chunk_metadata.txt"

GEMINI_MODEL = "gemini-2.5-flash"
GENAI_API_KEY = os.getenv("GOOGLE_API_KEY")
assert GENAI_API_KEY, "Please set GOOGLE_API_KEY env var."
genai.configure(api_key=GENAI_API_KEY)

def batch_paragraphs(paragraphs, batch_size=3):
    for i in range(0, len(paragraphs), batch_size):
        batch = "\n\n".join(paragraphs[i:i+batch_size])
        yield batch

def mark_processed(file_path: Path):
    file_path.with_suffix(file_path.suffix + ".processed").touch()

def is_processed(file_path: Path) -> bool:
    return file_path.with_suffix(file_path.suffix + ".processed").exists()


def extract_text(file_path: Path) -> str:
    if file_path.suffix.lower() == ".pdf":
        try:
            doc = fitz.open(str(file_path))
            return "\n".join(page.get_text() for page in doc)
        except Exception as e:
            print(f"⚠️  MuPDF Error when parsing {file_path.name}: {e}")
            return ""

    if file_path.suffix.lower() == ".jsonl":
        lines = file_path.read_text(encoding="utf-8").splitlines()
        parts = []
        for i, line in enumerate(lines):
            try:
                obj = json.loads(line)
                text = obj.get("content") or str(obj)
                parts.append(text)
            except json.JSONDecodeError as e:
                print(f"⚠️  JSONL parse error line {i + 1} in {file_path.name}: {e}")
        return "\n\n".join(parts)

    if file_path.suffix.lower() == ".json":
        try:
            data = json.loads(file_path.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return "\n\n".join(x.get("content", str(x)) if isinstance(x, dict) else str(x) for x in data)
            return str(data)
        except Exception as e:
            print(f"⚠️  JSON parse error in {file_path.name}: {e}")
            return ""

    if file_path.suffix.lower() == ".txt":
        return file_path.read_text(encoding="utf-8")

    raise ValueError(f"Unsupported file type: {file_path.suffix}")



def _parse_gemini_output(txt: str) -> List[str]:
    chunks = []
    for line in txt.splitlines():
        if not line.strip():
            continue
        if any(ch.isdigit() for ch in line[:3]):
            parts = line.split(".", 1)
            if len(parts) == 2:
                chunk = parts[1].strip()
                if chunk:
                    chunks.append(chunk)
        else:
            chunks.append(line.strip())
    return chunks


def process_new_files(input_dir: Path) -> List[str]:
    paragraphs: List[str] = []
    for file in input_dir.iterdir():
        print(f"🕵️ Scanning: {file.name} | suffix = {file.suffix}")
        if file.suffix.lower() not in {".pdf", ".txt", ".json", ".jsonl"}:
            print(f"❌ Skipped (unsupported type): {file.name}")
            continue
        if is_processed(file):
            print(f"⏩ Skipped (already processed): {file.name}")
            continue

        try:
            raw_text = extract_text(file)
            parts = [p.strip() for p in raw_text.split("\n\n") if p.strip()]
            paragraphs.extend(parts)
            mark_processed(file)
            print(f"✅ parsed {file.name} ({len(parts)} paragraphs)")
        except Exception as e:
            print(f"⚠️  Skipped {file.name}: {e}")
    return paragraphs


def run_pipeline(input_folder: Path):
    input_folder.mkdir(exist_ok=True)
    TEMP_FOLDER.mkdir(exist_ok=True)
    OUTPUT_FOLDER.mkdir(exist_ok=True)

    paragraphs = process_new_files(input_folder)
    if not paragraphs:
        print("No new documents to process. Bye.")
        return

    print(f"Total paragraphs to chunk: {len(paragraphs)}")

    # batch paragraphs
    batches = list(batch_paragraphs(paragraphs))

    raw_chunks = asyncio.run(chunk_all(batches))

    # 注意：raw_chunks 里每个batch回来的是多个句子，需要 parse
    all_chunks = []
    for raw in raw_chunks:
        all_chunks.extend(_parse_gemini_output(raw))

    unique_chunks = list(dict.fromkeys(all_chunks))
    print(f"Propositions generated (deduplicated): {len(unique_chunks)}")

    TEMP_CHUNK_FILE.write_text("\n".join(unique_chunks), encoding="utf-8")

    run_incremental_indexing(
        chunk_file=str(TEMP_CHUNK_FILE),
        index_file=str(INDEX_FILE),
        metadata_file=str(METADATA_FILE),
    )

    print("🎉 Pipeline complete.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="input_files")
    args = parser.parse_args()

    run_pipeline(Path(args.input))
