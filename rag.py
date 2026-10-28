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

    def get_interview_questions(
        self,
        interview_type: str,
        domain: str,
        exclude_questions: List[str] = None,
        k: int = 5
    ) -> List[Dict[str, Any]]:
        """Retrieve a diverse, non-repeating set of k interview questions."""
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            raw = json.load(f)

        # Filter candidates based on interview_type and domain
        itype_norm = str(interview_type or "CS").strip().lower()
        domain_norm = str(domain or "").strip().lower()

        candidates = []
        for r in raw:
            r_type = str(r.get("interview_type", "")).strip().lower()
            r_domain = str(r.get("domain", "")).strip().lower()

            if itype_norm == "technical":
                if r_type == "technical" and (not domain_norm or r_domain == domain_norm):
                    candidates.append(r)
            elif itype_norm in ("cs", "computer science"):
                if r_type == "cs" or r_domain == "general computer science":
                    candidates.append(r)
            elif itype_norm in ("hr", "behavioral"):
                if r_type == "hr" or r_domain == "general hr":
                    candidates.append(r)
            else:
                if r_type == itype_norm or r_domain == domain_norm:
                    candidates.append(r)

        if not candidates:
            # Fallback to any questions in this interview type or domain
            candidates = [r for r in raw if r.get("interview_type", "").lower() == itype_norm or r.get("domain", "").lower() == domain_norm]
        if not candidates:
            candidates = raw[:k]

        def normalize_q_text(text: str) -> str:
            text = str(text or "").strip()
            if "Expected Concepts:" in text:
                text = text.split("Expected Concepts:", 1)[0].strip()
            # Strip meta-interview wrappers requested by user
            import re
            text = re.sub(r"\s+to an interviewer[\.\?\!]*$", "", text, flags=re.IGNORECASE).strip()
            text = re.sub(r"^how would you explain this in an interview:\s*", "", text, flags=re.IGNORECASE).strip()
            text = re.sub(r"^how would you explain what (is|are)\s+", r"What \1 ", text, flags=re.IGNORECASE).strip()
            text = re.sub(r"^how would you explain how\s+", "How ", text, flags=re.IGNORECASE).strip()
            text = re.sub(r"^how would you explain the difference\s+", "What is the difference ", text, flags=re.IGNORECASE).strip()
            text = re.sub(r"^how would you explain\s+(what|how|why|where|when|can)\s+", r"\1 ", text, flags=re.IGNORECASE).strip()
            text = re.sub(r"[\.\!\?]+$", "", text).strip()

            first_word = text.split()[0].lower() if text.split() else ""
            if first_word in ("what", "how", "why", "where", "when", "can", "which", "is", "are", "do", "does", "who"):
                text = text + "?"
            elif first_word in ("explain", "describe", "tell", "compare", "define"):
                text = text + "."
            else:
                text = text + "?"

            if text:
                text = text[0].upper() + text[1:]
            for acr in ["Java", "Python", "SQL", "DSA", "IP", "TCP", "UDP", "DNS", "HTTP", "API", "REST", "AI", "ML", "NLP", "BFS", "DFS", "SDLC", "ACID", "HTML", "CSS", "OS", "DBMS", "CN", "OOP", "BST", "JVM"]:
                text = re.sub(r"\b" + re.escape(acr) + r"\b", acr, text, flags=re.IGNORECASE)
            return text

        # Clean all candidates
        cleaned_pool = []
        seen_q = set()
        for r in candidates:
            q_text = normalize_q_text(r.get("question", ""))
            if not q_text or q_text.lower() in seen_q:
                continue
            seen_q.add(q_text.lower())

            kw = r.get("keywords", [])
            if isinstance(kw, str):
                kw = [x.strip() for x in kw.split(",") if x.strip()]

            cleaned_pool.append({
                "id": r.get("id", ""),
                "question": q_text,
                "concept": r.get("concept", "") or r.get("category", "") or domain,
                "keywords": kw[:8],
                "category": r.get("category", ""),
                "domain": r.get("domain", domain)
            })

        # Exclude questions already asked to this user
        ex_set = set(normalize_q_text(q).lower() for q in (exclude_questions or []) if q)
        non_excluded = [c for c in cleaned_pool if c["question"].lower() not in ex_set]

        if len(non_excluded) >= k:
            pool = non_excluded
        else:
            # Pool exhausted: reset exclusions so user can practice continuously
            pool = cleaned_pool

        # Concept-diverse selection: group by concept to avoid picking questions on the same topic
        by_concept: Dict[str, List[Dict[str, Any]]] = {}
        for item in pool:
            concept_key = (item.get("concept") or item.get("category") or item["id"]).strip().lower()
            by_concept.setdefault(concept_key, []).append(item)

        concept_keys = list(by_concept.keys())
        random.shuffle(concept_keys)

        selected = []
        for ck in concept_keys[:k]:
            q_choice = random.choice(by_concept[ck])
            selected.append(q_choice)

        # If we need more to reach k, sample from remaining items
        if len(selected) < k:
            selected_ids = {s["id"] for s in selected}
            remaining = [c for c in pool if c["id"] not in selected_ids]
            if remaining:
                needed = min(k - len(selected), len(remaining))
                selected.extend(random.sample(remaining, needed))

        random.shuffle(selected)
        return selected[:k]

    def search_fast(self, interview_type: str, domain: str, k: int = 8) -> List[Dict[str, Any]]:
        """Fast interview retrieval: dynamic concept-diverse sampling."""
        questions = self.get_interview_questions(interview_type, domain, k=k)
        return [
            {
                "id": q["id"],
                "document": f"Question: {q['question']}\nExpected Concepts: {', '.join(q['keywords'])}",
                "metadata": {
                    "interview_type": interview_type,
                    "domain": domain,
                    "concept": q["concept"],
                    "keywords": ", ".join(q["keywords"]),
                    "category": q.get("category", "")
                },
                "distance": None
            }
            for q in questions
        ]

    def search(self, query: str, interview_type: str, domain: str, k: int = 8) -> List[Dict[str, Any]]:
        # Live path: use the precomputed semantic RAG result list.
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

