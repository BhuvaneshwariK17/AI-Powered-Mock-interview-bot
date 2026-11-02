import json
import re
from pathlib import Path
from typing import Dict, List

HR_CONCEPT_SYNONYMS: Dict[str, List[str]] = {
    # Introduction & Profile
    "background": ["background", "pursuing", "student", "graduate", "graduating", "education", "b.tech", "degree", "college", "university", "studies"],
    "degree": ["degree", "b.tech", "btech", "engineering", "b.e", "bachelor", "master", "college", "university"],
    "projects": ["project", "projects", "built", "developed", "created", "application", "applications", "system", "designed", "implemented", "bot"],
    "skills": ["skills", "technologies", "proficient", "stack", "languages", "tools", "competencies", "expertise"],
    "passion": ["passion", "passionate", "enthusiastic", "excited", "love", "interest", "drive", "dedicated"],
    "career goals": ["goal", "goals", "aspiration", "aspirations", "aspire", "objective", "aim", "future"],
    "career aspirations": ["goal", "goals", "aspiration", "aspirations", "aspire", "objective", "aim", "future"],
    "experience": ["experience", "background", "work", "projects", "practical", "internship"],

    # Motivation & Culture
    "culture": ["culture", "values", "work culture", "environment", "team dynamics", "workplace"],
    "growth": ["growth", "grow", "progression", "advance", "advancement", "career", "development"],
    "impact": ["impact", "value", "results", "outcome", "difference", "user impact"],
    "innovative technologies": ["innovative", "cutting-edge", "modern stack", "technology", "technologies", "scalable"],
    "contribute": ["contribute", "contribution", "contributing", "add value", "help"],
    "aligns with goals": ["align", "aligns", "matches", "fits", "synergy", "goals"],
    "learning opportunity": ["learning", "learn", "growth", "mentor", "upskill"],

    # Strengths & Soft Skills
    "problem-solving": ["problem solving", "problem-solving", "analytical", "troubleshoot", "debugging", "solve problems", "troubleshooting"],
    "problem-solving agility": ["problem solving", "problem-solving", "analytical", "troubleshoot", "debugging", "solve problems"],
    "fast learner": ["fast learner", "quick learner", "grasp quickly", "learn rapidly", "quick study"],
    "consistency": ["consistent", "consistency", "disciplined", "regular", "steady"],
    "clean code": ["clean code", "readable", "best practices", "maintainable", "structure"],
    "collaboration": ["collaborative", "collaboration", "collaborate", "teamwork", "partner", "cooperative", "teammates", "team", "supportive"],
    "collaborative team": ["collaborative", "collaboration", "collaborate", "teamwork", "partner", "cooperative", "team"],
    "perseverance": ["perseverance", "persistent", "patience", "resilience", "hard work"],
    "analytical thinking": ["analytical", "analysis", "logic", "logical", "reasoning"],
    "adaptability": ["adapt", "adaptability", "adaptable", "flexible", "flexibility", "resilient", "pivot", "adjust"],
    "reliability": ["reliable", "reliability", "dependable", "consistent", "trustworthy"],
    "dependable and punctual": ["dependable", "reliable", "trustworthy", "consistent", "punctual"],

    # Weaknesses & Improvement
    "self-awareness": ["self-aware", "self-awareness", "recognized", "acknowledged", "realized", "conscious"],
    "public speaking": ["public speaking", "presentation", "presenting", "speaking in public", "communication"],
    "delegation": ["delegate", "delegating", "delegation", "sharing workload", "divide"],
    "active steps": ["active steps", "steps", "actions", "practicing", "working on"],
    "practice": ["practice", "practise", "practicing", "routine", "exercises", "projects"],
    "measurable progress": ["progress", "improvement", "improving", "better", "milestone"],
    "perfectionism": ["perfectionism", "over-engineering", "detail-oriented", "balance"],

    # Teamwork & Leadership
    "shared goal": ["shared goal", "common goal", "target", "objective", "milestone", "outcome"],
    "divided tasks": ["divide", "divided", "distributed", "delegated", "assigned", "split", "organization"],
    "open communication": ["communication", "transparency", "transparent", "open dialogue", "feedback", "discuss", "standup"],
    "mutual support": ["support", "supportive", "helped", "helping", "assistance", "pair programming"],
    "successful outcome": ["success", "successful", "delivered", "outcome", "completed", "deployed"],
    "took initiative": ["initiative", "proactive", "stepped up", "took charge", "volunteered"],
    "proactive initiative": ["initiative", "proactive", "stepped up", "took charge", "volunteered"],
    "ownership": ["ownership", "accountability", "responsibility", "responsible", "take charge", "initiative"],
    "ownership mindset": ["ownership", "accountability", "responsibility", "responsible", "take charge", "initiative"],

    # Conflict Resolution
    "stay calm": ["stay calm", "calm", "composed", "composure", "cool-headed", "patience"],
    "active listening": ["active listening", "listen actively", "listened", "listening", "hear", "understand"],
    "understand perspectives": ["perspective", "viewpoint", "understand", "empathy", "listen"],
    "focus on facts": ["facts", "data-backed", "objective", "benchmarks", "evidence"],
    "healthy debate": ["debate", "discussion", "discuss", "pros and cons", "explore"],
    "mutual resolution": ["resolution", "resolve", "resolved", "consensus", "compromise", "agreement"],

    # Failure & Learning
    "owned mistake": ["owned", "admitted", "accountability", "took responsibility", "mistake", "error"],
    "analyzed root cause": ["root cause", "analyzed why", "debugged", "underlying issue", "identified issue", "cause of the error"],
    "corrective action": ["corrective", "fix", "fixed", "rectified", "resolved", "prevent"],
    "growth mindset": ["growth mindset", "lesson", "learned", "learning", "improved", "takeaway"],

    # Pressure & Time Management
    "prioritize tasks": ["prioritize", "priority", "prioritizing", "urgent", "importance", "eisenhower", "planning"],
    "break into milestones": ["break into", "milestones", "smaller steps", "subtasks", "manageable"],
    "time management": ["time management", "schedule", "planning", "pomodoro", "deadline", "track progress"],
    "timely delivery": ["delivery", "delivered", "on time", "deadline", "completed"],

    # Problem Solving
    "identified root cause": ["root cause", "identified cause", "cause of the errors", "debugged", "diagnosed", "isolate"],
    "systematic debugging": ["debugging", "debugged", "troubleshoot", "step by step", "researched", "tested"],
    "implemented fix": ["implemented", "fixed", "fix", "resolved", "solution", "repaired"],
    "tested thoroughly": ["tested", "testing", "verified", "validation", "checked"],
    "measurable impact": ["impact", "outcome", "result", "speedup", "improvement"],

    # Ethics & Quality
    "integrity": ["integrity", "ethical", "honest", "honesty", "moral", "principles"],
    "company policy compliance": ["compliance", "policy", "guidelines", "code of conduct", "regulations"],
    "official documentation": ["documentation", "docs", "official guide", "specs", "whitepaper", "resources"]
}


def normalize(value: str) -> str:
    """Normalize whitespace and lower-case text."""
    return re.sub(r"\s+", " ", str(value or "").lower()).strip()


def match_concept(kw: str, answer_normalized: str) -> bool:
    """Check if a keyword or its conceptual variations/synonyms are demonstrated in the answer."""
    kw_norm = normalize(kw).replace("-", " ")
    ans = answer_normalized.replace("-", " ")
    if not kw_norm or not ans:
        return False

    # 1. Direct substring match
    if kw_norm in ans:
        return True

    # 2. Known concept synonyms
    syns = HR_CONCEPT_SYNONYMS.get(kw.lower(), [])
    for syn in syns:
        syn_norm = normalize(syn).replace("-", " ")
        if syn_norm in ans:
            return True

    # 3. Multi-word phrase matching: check if major words appear in answer
    words = [w for w in kw_norm.split() if len(w) > 3]
    if len(words) >= 2:
        ans_words = ans.split()
        if all(any(w[:min(len(w), 5)] in ans_w for ans_w in ans_words) for w in words):
            return True

    # 4. Single-word stem matching (e.g., 'collaborat' in 'collaboration', 'adapt' in 'adaptability')
    if len(kw_norm) >= 5 and " " not in kw_norm:
        stem = kw_norm[:min(len(kw_norm), 6)]
        for ans_word in ans.split():
            if ans_word.startswith(stem) or (len(ans_word) >= 5 and ans_word[:5] == stem[:5]):
                return True

    return False


def keyword_score(answer: str, keywords: List[str]) -> int:
    """Evaluate an answer against expected keywords or concepts."""
    answer_n = normalize(answer)
    if not keywords:
        return 5
    hits = 0
    for kw in keywords:
        if match_concept(kw, answer_n):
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
