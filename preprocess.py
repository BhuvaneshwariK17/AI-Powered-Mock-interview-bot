import re
from typing import Any, Dict, List, Tuple

def clean_text(value: str) -> str:
    """Basic NLP preprocessing for short interview records."""
    if value is None:
        return ""
    value = str(value)
    value = re.sub(r"\s+", " ", value).strip()
    return value

def validate_and_clean(records: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
    """Remove empty/invalid records and duplicate question IDs/text."""
    cleaned = []
    seen_ids = set()
    seen_questions = set()
    stats = {
        "input": len(records),
        "removed_missing": 0,
        "removed_duplicates": 0,
        "output": 0,
    }

    for record in records:
        q = clean_text(record.get("question", ""))
        rid = clean_text(record.get("id", ""))
        if not rid or not q:
            stats["removed_missing"] += 1
            continue

        normalized = q.lower()
        if rid in seen_ids or normalized in seen_questions:
            stats["removed_duplicates"] += 1
            continue

        item = dict(record)
        item["question"] = q
        item["concept"] = clean_text(item.get("concept", ""))
        item["category"] = clean_text(item.get("category", ""))
        item["interview_type"] = clean_text(item.get("interview_type", ""))
        item["domain"] = clean_text(item.get("domain", ""))
        item["keywords"] = [clean_text(x) for x in item.get("keywords", []) if clean_text(x)]
        cleaned.append(item)
        seen_ids.add(rid)
        seen_questions.add(normalized)

    stats["output"] = len(cleaned)
    return cleaned, stats

def to_document(record: Dict[str, Any]) -> str:
    """Create a compact document used for embedding and RAG."""
    return (
        f"Interview Type: {record['interview_type']}\n"
        f"Domain: {record['domain']}\n"
        f"Category: {record['category']}\n"
        f"Concept: {record['concept']}\n"
        f"Question: {record['question']}\n"
        f"Expected Concepts: {', '.join(record.get('keywords', []))}"
    )
