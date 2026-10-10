from pathlib import Path
import json

from evaluation import run_retrieval_benchmark
from rag import RAGStore

BASE = Path(__file__).resolve().parent

if __name__ == "__main__":
    store = RAGStore()
    if not store.is_ready():
        print("Building ChromaDB index...")
        print(store.rebuild())

    result = run_retrieval_benchmark(
        store,
        str(BASE / "data" / "retrieval_eval.json"),
        k=5
    )
    print(json.dumps(result, indent=2))
    print("\nSummary")
    print("-------")
    print(f"Precision@5: {result['precision_at_k']:.3f}")
    print(f"Recall@5:    {result['recall_at_k']:.3f}")
    print(f"Hit@5:       {result['hit_at_k']:.3f}")
