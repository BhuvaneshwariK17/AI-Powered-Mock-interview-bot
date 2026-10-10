import json
import re
from pathlib import Path
from typing import Dict, List

def normalize(value: str) -> str:
    return re.sub(r"\s+", " ", str(value or "").lower()).strip()

def keyword_score(answer: str, keywords: List[str]) -> int:
    answer_n = normalize(answer)
    if not keywords:
        return 5
    hits = 0
    for kw in keywords:
        if normalize(kw) and normalize(kw) in answer_n:
            hits += 1
    score = round((hits / len(keywords)) * 10)
    words = len(answer.split())
    if words < 5:
        score = min(score, 4)
    elif words < 10:
        score = min(score, 7)
    return max(0, min(10, score))

def retrieval_hit_at_k(results: List[Dict], relevant_ids: List[str]) -> float:
    retrieved = {r["id"] for r in results}
    relevant = set(relevant_ids)
    return 1.0 if retrieved.intersection(relevant) else 0.0

def precision_at_k(results: List[Dict], relevant_ids: List[str], k: int) -> float:
    top = results[:k]
    relevant = set(relevant_ids)
    if not top:
        return 0.0
    return sum(1 for r in top if r["id"] in relevant) / len(top)

def recall_at_k(results: List[Dict], relevant_ids: List[str], k: int) -> float:
    relevant = set(relevant_ids)
    if not relevant:
        return 0.0
    top = {r["id"] for r in results[:k]}
    return len(top.intersection(relevant)) / len(relevant)

def run_retrieval_benchmark(rag_store, eval_file: str, k: int = 5) -> Dict:
    with open(eval_file, "r", encoding="utf-8") as f:
        items = json.load(f)

    rows = []
    p_values, r_values, hit_values = [], [], []

    for item in items:
        query = item["query"]
        results = rag_store.search(
            query=query,
            interview_type=item["interview_type"],
            domain=item["domain"],
            k=max(k, 8),
        )
        p = precision_at_k(results, item["relevant_ids"], k)
        r = recall_at_k(results, item["relevant_ids"], k)
        h = retrieval_hit_at_k(results, item["relevant_ids"])
        p_values.append(p)
        r_values.append(r)
        hit_values.append(h)
        rows.append({
            "query": query,
            "precision_at_k": round(p, 4),
            "recall_at_k": round(r, 4),
            "hit_at_k": round(h, 4),
            "retrieved_ids": [x["id"] for x in results[:k]],
        })

    return {
        "k": k,
        "queries": len(items),
        "precision_at_k": round(sum(p_values) / len(p_values), 4) if p_values else 0,
        "recall_at_k": round(sum(r_values) / len(r_values), 4) if r_values else 0,
        "hit_at_k": round(sum(hit_values) / len(hit_values), 4) if hit_values else 0,
        "details": rows,
    }
