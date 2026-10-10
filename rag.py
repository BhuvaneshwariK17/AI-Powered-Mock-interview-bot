import json
import os
from pathlib import Path
from typing import Any, Dict, List
import random

import chromadb
import requests

from preprocess import to_document, validate_and_clean

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "questions.json"

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
EMBEDDING_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
CHROMA_DIR = str(BASE_DIR / "chroma_db")
COLLECTION_NAME = "mock_interview_questions"
CACHE_FILE = BASE_DIR / "chroma_db" / "retrieval_cache.json"

class RAGStore:
    def __init__(self):
        self.client = chromadb.PersistentClient(path=CHROMA_DIR)
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"}
        )
        self.retrieval_cache = self._load_cache()


    def _load_cache(self) -> Dict[str, List[str]]:
        try:
            if CACHE_FILE.exists():
                with open(CACHE_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return {}

    def _save_cache(self) -> None:
        CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(self.retrieval_cache, f, indent=2)

    @staticmethod
    def _cache_key(interview_type: str, domain: str) -> str:
        return f"{interview_type}|||{domain}"

    def load_records(self) -> List[Dict[str, Any]]:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            raw = json.load(f)
        cleaned, stats = validate_and_clean(raw)
        self.preprocessing_stats = stats
        return cleaned

    def ollama_embed(self, texts: List[str]) -> List[List[float]]:
        # Batch embedding requests to avoid Ollama /api/embed 400 errors
        # when a large collection is indexed at once.
        all_embeddings = []
        batch_size = 32

        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            response = requests.post(
                f"{OLLAMA_URL}/api/embed",
                json={"model": EMBEDDING_MODEL, "input": batch},
                timeout=120,
            )
            response.raise_for_status()
            data = response.json()
            embeddings = data.get("embeddings")
            if not embeddings:
                raise RuntimeError(f"Ollama did not return embeddings for batch {i // batch_size + 1}.")
            all_embeddings.extend(embeddings)

        return all_embeddings

    def rebuild(self) -> Dict[str, int]:
        records = self.load_records()
        self.client.delete_collection(COLLECTION_NAME)
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"}
        )
        self.retrieval_cache = self._load_cache()

        documents = [to_document(r) for r in records]
        embeddings = self.ollama_embed(documents)

        self.collection.add(
            ids=[r["id"] for r in records],
            documents=documents,
            embeddings=embeddings,
            metadatas=[
                {
                    "interview_type": r["interview_type"],
                    "domain": r["domain"],
                    "category": r["category"],
                    "concept": r["concept"],
                    "keywords": ", ".join(r.get("keywords", [])),
                }
                for r in records
            ],
        )

        # Precompute the six fixed interview-scope retrieval lists once during
        # index building. This moves the expensive query-embedding step out of
        # the live interview path. Runtime question selection is then instant.
        scopes = [("CS", "General Computer Science"), ("HR", "General HR")]
        scopes += [("Technical", d) for d in ("Java", "Python", "SQL", "DSA")]
        self.retrieval_cache = {}
        for interview_type, domain in scopes:
            query = f"interview questions for {interview_type} {domain}"
            matches = self._semantic_search(query, interview_type, domain, k=12)
            self.retrieval_cache[self._cache_key(interview_type, domain)] = [m["id"] for m in matches]
        self._save_cache()

        return {
            "records": len(records),
            "removed_missing": self.preprocessing_stats["removed_missing"],
            "removed_duplicates": self.preprocessing_stats["removed_duplicates"],
        }

    def is_ready(self) -> bool:
        return self.collection.count() > 0

    def _semantic_search(self, query: str, interview_type: str, domain: str, k: int = 8) -> List[Dict[str, Any]]:
        query_embedding = self.ollama_embed([query])[0]
        n = min(max(k * 4, 20), max(self.collection.count(), 1))
        result = self.collection.query(query_embeddings=[query_embedding], n_results=n)
        ids = result.get("ids", [[]])[0]
        docs = result.get("documents", [[]])[0]
        metas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]
        matches = []
        for i, rid in enumerate(ids):
            meta = metas[i] or {}
            if meta.get("interview_type") == interview_type and meta.get("domain") == domain:
                matches.append({"id": rid, "document": docs[i], "metadata": meta, "distance": distances[i] if i < len(distances) else None})
            if len(matches) >= k:
                break
        if len(matches) < k:
            for i, rid in enumerate(ids):
                meta = metas[i] or {}
                if meta.get("domain") == domain and not any(x["id"] == rid for x in matches):
                    matches.append({"id": rid, "document": docs[i], "metadata": meta, "distance": distances[i] if i < len(distances) else None})
                if len(matches) >= k:
                    break
        return matches[:k]

    def search_fast(self, interview_type: str, domain: str, k: int = 8) -> List[Dict[str, Any]]:
        """Fast interview retrieval: cached semantic IDs first, local KB fallback."""
        cached_ids = self.retrieval_cache.get(self._cache_key(interview_type, domain), [])
        if cached_ids and self.collection.count() > 0:
            wanted = cached_ids[:max(k, 8)]
            result = self.collection.get(ids=wanted, include=["documents", "metadatas"])
            by_id = {rid: i for i, rid in enumerate(result.get("ids", []))}
            out = []
            for rid in wanted:
                i = by_id.get(rid)
                if i is not None:
                    out.append({"id": rid, "document": result["documents"][i], "metadata": result["metadatas"][i] or {}, "distance": None})
            if len(out) >= k:
                return out[:k]
        # Fresh extractions do not block on Ollama. Use the same local knowledge
        # base and domain/type constraints immediately.
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            raw = json.load(f)
        candidates = [r for r in raw if r.get("interview_type") == interview_type and r.get("domain") == domain]
        candidates.sort(key=lambda r: r.get("id", ""))
        return [{"id": r.get("id", ""), "document": to_document(r), "metadata": {"interview_type": r.get("interview_type", ""), "domain": r.get("domain", ""), "category": r.get("category", ""), "concept": r.get("concept", ""), "keywords": ", ".join(r.get("keywords", []))}, "distance": None} for r in candidates[:k]]

    def search(self, query: str, interview_type: str, domain: str, k: int = 8) -> List[Dict[str, Any]]:
        # Live path: use the precomputed semantic RAG result list. No Ollama
        # embedding call is needed during an interview.
        cached_ids = self.retrieval_cache.get(self._cache_key(interview_type, domain), [])
        if cached_ids:
            wanted = cached_ids[:max(k, 8)]
            result = self.collection.get(ids=wanted, include=["documents", "metadatas"])
            by_id = {rid: i for i, rid in enumerate(result.get("ids", []))}
            matches = []
            for rid in wanted:
                i = by_id.get(rid)
                if i is None:
                    continue
                matches.append({"id": rid, "document": result["documents"][i], "metadata": result["metadatas"][i] or {}, "distance": None})
            return matches[:k]
        return self._semantic_search(query, interview_type, domain, k=k)
