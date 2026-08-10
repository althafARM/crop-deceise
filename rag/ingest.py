"""
RAG ingestion pipeline (assignment requirement 4d).

Chunking strategy: each knowledge-base document is small and already
written as one coherent unit per disease/disorder (~150-300 words), so we
split on blank-line paragraph boundaries and merge them back up to a
target ~600 character chunk size with ~80 character overlap. This keeps
each chunk topically coherent (e.g. "Symptoms" doesn't get separated from
its disease name) while still allowing multiple chunks for longer docs.

Embedding model: sentence-transformers/all-MiniLM-L6-v2 (free, runs
locally/CPU, 384-dim, good quality/speed tradeoff for short agronomy text
- avoids paying for an embeddings API for a 23-document corpus).

Vector store: FAISS (IndexFlatIP over normalized embeddings = cosine
similarity), persisted to rag/vectorstore/index.faiss + chunks.json so the
Streamlit app doesn't have to re-embed on every run.
"""
import json
import os

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

KB_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "knowledge_base")
STORE_DIR = os.path.join(os.path.dirname(__file__), "vectorstore")
INDEX_PATH = os.path.join(STORE_DIR, "index.faiss")
CHUNKS_PATH = os.path.join(STORE_DIR, "chunks.json")

EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
CHUNK_TARGET_CHARS = 600
CHUNK_OVERLAP_CHARS = 80


def chunk_document(text: str, source: str):
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks = []
    buf = ""
    for para in paragraphs:
        if buf and len(buf) + len(para) + 1 > CHUNK_TARGET_CHARS:
            chunks.append(buf.strip())
            # start next chunk with overlap tail of the previous chunk
            buf = buf[-CHUNK_OVERLAP_CHARS:] + "\n" + para
        else:
            buf = (buf + "\n" + para).strip() if buf else para
    if buf.strip():
        chunks.append(buf.strip())
    return [{"source": source, "text": c} for c in chunks]


def build_index():
    os.makedirs(STORE_DIR, exist_ok=True)
    all_chunks = []
    for fname in sorted(os.listdir(KB_DIR)):
        if not fname.endswith(".md"):
            continue
        with open(os.path.join(KB_DIR, fname), "r", encoding="utf-8") as f:
            text = f.read()
        all_chunks.extend(chunk_document(text, source=fname))

    print(f"Loaded {len(all_chunks)} chunks from {KB_DIR}")

    model = SentenceTransformer(EMBED_MODEL_NAME)
    texts = [c["text"] for c in all_chunks]
    embeddings = model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)

    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)  # inner product on normalized vectors = cosine similarity
    index.add(embeddings.astype(np.float32))

    faiss.write_index(index, INDEX_PATH)
    with open(CHUNKS_PATH, "w", encoding="utf-8") as f:
        json.dump(all_chunks, f, ensure_ascii=False, indent=2)

    print(f"Wrote FAISS index ({index.ntotal} vectors, dim={dim}) to {INDEX_PATH}")
    print(f"Wrote chunk metadata to {CHUNKS_PATH}")


if __name__ == "__main__":
    build_index()
