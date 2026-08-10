"""
RAG retrieval evaluation (assignment requirement 4d: "run 5 sample queries
and comment on whether the retrieved context is actually relevant").

Run: python tests/test_retrieval.py
Requires the index to already be built: python rag/ingest.py

This script prints the top-3 retrieved chunks per query. See README.md
"RAG Retrieval Evaluation" section for the written commentary on results.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from rag.retriever import retrieve

SAMPLE_QUERIES = [
    "leaves turning yellow with dark sunken spots on the fruit",
    "white powdery coating on the upper side of leaves",
    "sudden wilting of the whole plant even though soil is moist, plant collapses within days",
    "leaves are curling upward and puckered, plant looks stunted and bushy",
    "black rot spreading rapidly from the base of the stem after heavy rain, white cottony growth visible",
]

if __name__ == "__main__":
    for i, q in enumerate(SAMPLE_QUERIES, 1):
        print(f"\n=== Query {i}: {q}")
        results = retrieve(q, k=3)
        for r in results:
            print(f"  [{r['score']:.3f}] {r['source']}: {r['text'][:100].replace(chr(10), ' ')}...")
