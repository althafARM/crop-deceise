"""
Retriever tool used by the Diagnosis Agent (tool-use pattern).
Loads the FAISS index built by ingest.py and returns top-k chunks for a
query, each with a similarity score and source document name.
"""
import json
import os
from functools import lru_cache
from typing import List, Dict

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

STORE_DIR = os.path.join(os.path.dirname(__file__), "vectorstore")
INDEX_PATH = os.path.join(STORE_DIR, "index.faiss")
CHUNKS_PATH = os.path.join(STORE_DIR, "chunks.json")
EMBED_MODEL_NAME = "all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def _load():
    if not os.path.exists(INDEX_PATH) or not os.path.exists(CHUNKS_PATH):
        raise FileNotFoundError(
            "Vector index not found. Run `python rag/ingest.py` first to build it."
        )
    index = faiss.read_index(INDEX_PATH)
    with open(CHUNKS_PATH, "r", encoding="utf-8") as f:
        chunks = json.load(f)
    model = SentenceTransformer(EMBED_MODEL_NAME)
    return index, chunks, model


def retrieve(query: str, k: int = 3) -> List[Dict]:
    index, chunks, model = _load()
    q_emb = model.encode([query], convert_to_numpy=True, normalize_embeddings=True).astype(np.float32)
    scores, ids = index.search(q_emb, k)
    results = []
    for score, idx in zip(scores[0], ids[0]):
        if idx == -1:
            continue
        chunk = chunks[idx]
        results.append({
            "source": chunk["source"],
            "text": chunk["text"],
            "score": float(score),
        })
    return results
