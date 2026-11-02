import json
import os
import random
import re
import time
import threading
import uuid
from pathlib import Path

import requests
from flask import Flask, jsonify, render_template, request

from evaluation import keyword_score, match_concept, normalize
from rag import RAGStore

BASE_DIR = Path(__file__).resolve().parent
MODEL = os.getenv("OLLAMA_MODEL", "gemma4:latest")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
QUESTIONS_FILE = BASE_DIR / "data" / "questions.json"

app = Flask(__name__)
rag = RAGStore()
evaluation_jobs = {}
evaluation_lock = threading.Lock()


def call_ollama(prompt: str, temperature: float = 0.0, num_predict: int = 120, timeout: int = 90):
    payload = {
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "keep_alive": "30m",
        "options": {
            "temperature": temperature,
            "num_predict": num_predict,
            "num_ctx": 768,
        },
        "think": False,
    }
    response = requests.post(f"{OLLAMA_URL}/api/generate", json=payload, timeout=timeout)
    response.raise_for_status()
    return response.json().get("response", "")


def extract_json(text: str):
    text = text.strip()
    try:
        return json.loads(text)
    except Exception:
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if match:
            return json.loads(match.group(0))
        raise ValueError("Model did not return valid JSON.")


def get_records():
    with open(QUESTIONS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def ensure_rag_ready():
    # Never rebuild the 300-record embedding index during an interview.
    # If an extracted project has no Chroma index yet, use the instant
    # metadata retrieval fallback in RAGStore instead of blocking the UI.
    return rag.is_ready()


def clean_list(value, limit=6):
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list):
        return []
    out = []
    for item in value:
        item = str(item).strip()
        if item and item not in out:
            out.append(item)
    return out[:limit]


def local_evaluation(answer, keywords, interview_type="CS"):
    score = keyword_score(answer, keywords)
    answer_n = normalize(answer)
    matched = [k for k in keywords if match_concept(k, answer_n)]
    missing = [k for k in keywords if not match_concept(k, answer_n)]
    if score >= 9:
        rating = "Excellent"
    elif score >= 8:
        rating = "Very Good"
    elif score >= 6:
        rating = "Good"
    elif score >= 4:
        rating = "Developing"
    else:
        rating = "Needs Improvement"

    is_hr = str(interview_type).upper() == "HR"
    strengths = []
    if matched:
        strengths.append("You addressed: " + ", ".join(matched[:3]) + ".")
    if len(answer.split()) >= 10:
        strengths.append("Your answer contains enough explanation to assess the key points.")
    elif answer.strip():
        strengths.append("You gave a direct response to the question.")
    suggestions = []
    if missing:
        term = "behavioral answer concepts" if is_hr else "missing concepts"
        suggestions.append(f"Cover the {term}: " + ", ".join(missing[:3]) + ".")
    suggestions.append(
        "Use the STAR method (Situation → Task → Action → Result) with concrete examples."
        if is_hr
        else "Add a short example or use case to make the explanation interview-ready."
    )
    return {
        "score": score,
        "rating": rating,
        "strengths": strengths[:2],
        "covered_concepts": matched[:6],
        "missing_concepts": missing[:6],
        "feedback": f"Instant preliminary evaluation: {len(matched)} of {len(keywords)} expected concepts were matched.",
        "suggestions": suggestions[:2],
        "interview_tip": (
            "Use the STAR method: Situation → Task → Action → Result."
            if is_hr
            else "Use a clear structure: definition → key points → example → conclusion."
        ),
    }


def ai_evaluation_job(job_id, question, answer, keywords, concept, interview_type=""):
    is_hr = (str(interview_type).upper() == "HR") or ("HR" in str(concept))
    role_desc = "senior HR and behavioral placement interviewer" if is_hr else "placement interviewer"
    rubric = (
        "Look for STAR method (Situation, Task, Action, Result), communication clarity, ownership, and practical impact."
        if is_hr
        else "Look for technical accuracy, core principles, and practical examples."
    )
    prompt = f"""You are a {role_desc}. Evaluate this answer.
Question: {question}
Concept: {concept}
Expected answer concepts: {', '.join(keywords)}
Student answer: {answer}
Evaluation rubric: {rubric}

Return ONLY JSON. Be specific and fair. Score 0-10.
Include: rating, 1-2 strengths, covered concepts, important missing/corrective concepts, 1-2 actionable suggestions, concise reason, one interview tip.
JSON: {{"score":0,"rating":"Developing","strengths":[],"covered_concepts":[],"missing_concepts":[],"feedback":"","suggestions":[],"interview_tip":""}}"""
    try:
        raw = call_ollama(prompt, num_predict=120, timeout=90)
        result = extract_json(raw)
        result["score"] = max(0, min(10, int(round(float(result.get("score", 0))))))
        result["rating"] = str(result.get("rating", "Developing")).strip() or "Developing"
        result["strengths"] = clean_list(result.get("strengths", []), 4)
        result["covered_concepts"] = clean_list(result.get("covered_concepts", []), 6)
        result["missing_concepts"] = clean_list(result.get("missing_concepts", []), 6)
        result["suggestions"] = clean_list(result.get("suggestions", []), 4)
        result["feedback"] = str(result.get("feedback", "AI evaluation completed.")).strip()
        result["interview_tip"] = str(
            result.get(
                "interview_tip",
                "Use the STAR method: Situation → Task → Action → Result." if is_hr else "Use definition → key points → example."
            )
        ).strip()
        with evaluation_lock:
            evaluation_jobs[job_id] = {"status": "done", "result": result, "mode": "gemma4_background"}
    except Exception as e:
        with evaluation_lock:
            evaluation_jobs[job_id] = {"status": "failed", "error": str(e)}


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    try:
        ollama_ok = requests.get(f"{OLLAMA_URL}/api/tags", timeout=3).ok
    except Exception:
        ollama_ok = False
    return jsonify({"status": "ok", "ollama_reachable": ollama_ok, "chat_model": MODEL, "embedding_model": os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text"), "chroma_records": rag.collection.count()})


@app.route("/build-index", methods=["POST"])
def build_index():
    try:
        stats = rag.rebuild()
        return jsonify({"success": True, "stats": stats})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/start-interview", methods=["POST"])
def start_interview():
    start = time.perf_counter()
    data = request.get_json(force=True) or {}
    interview_type = data.get("interview_type", "CS")
    domain = data.get("domain", "General Computer Science")
    exclude_questions = data.get("exclude_questions", [])
    try:
        # Dynamically retrieve 5 relevant, diverse, non-repeating interview questions
        questions = rag.get_interview_questions(
            interview_type=interview_type,
            domain=domain,
            exclude_questions=exclude_questions,
            k=5
        )
        if len(questions) < 5:
            questions = rag.get_interview_questions(
                interview_type=interview_type,
                domain=domain,
                k=5
            )
        latency = round(time.perf_counter() - start, 3)
        return jsonify({
            "success": True,
            "questions": questions,
            "retrieval_count": len(questions),
            "generation_latency_seconds": latency,
            "mode": "RAG-dynamic-diverse"
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/evaluate-answer", methods=["POST"])
def evaluate_answer():
    start = time.perf_counter()
    data = request.get_json(force=True) or {}
    question = str(data.get("question", "")).strip()
    answer = str(data.get("answer", "")).strip()
    keywords = clean_list(data.get("keywords", []), 8)
    concept = str(data.get("concept", "")).strip()
    interview_type = str(data.get("interview_type", "CS")).strip()
    if not answer:
        return jsonify({"success": False, "error": "Please enter an answer."}), 400

    # Return the useful preliminary evaluation immediately. Gemma 4 continues
    # in the background and the browser upgrades this result when ready.
    result = local_evaluation(answer, keywords, interview_type=interview_type)
    job_id = uuid.uuid4().hex
    with evaluation_lock:
        evaluation_jobs[job_id] = {"status": "processing"}
    threading.Thread(target=ai_evaluation_job, args=(job_id, question, answer, keywords, concept, interview_type), daemon=True).start()
    latency = round(time.perf_counter() - start, 3)
    return jsonify({"success": True, "result": result, "evaluation_latency_seconds": latency, "mode": "instant+gemma-background", "job_id": job_id})


@app.route("/evaluation-status/<job_id>")
def evaluation_status(job_id):
    with evaluation_lock:
        job = evaluation_jobs.get(job_id)
    if not job:
        return jsonify({"success": False, "error": "Evaluation job not found."}), 404
    return jsonify({"success": True, **job})


@app.route("/metadata")
def metadata():
    records = get_records()
    return jsonify({"total_questions": len(records), "by_type": {"CS": sum(1 for r in records if r["interview_type"] == "CS"), "HR": sum(1 for r in records if r["interview_type"] == "HR"), "Technical": sum(1 for r in records if r["interview_type"] == "Technical")}, "technical_domains": sorted({r["domain"] for r in records if r["interview_type"] == "Technical"})})


USERS_STORE_FILE = BASE_DIR / "data" / "users_store.json"
users_lock = threading.Lock()


def load_users_store():
    if not USERS_STORE_FILE.exists():
        initial = {}
        save_users_store(initial)
        return initial
    try:
        with open(USERS_STORE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_users_store(data):
    USERS_STORE_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(USERS_STORE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def calculate_student_stats(history):

    count = len(history)
    if count == 0:
        return {
            "tests_taken": 0,
            "average_score": 0.0,
            "growth_percentage": 0.0,
            "readiness_index": 0,
            "domain_breakdown": {},
            "recent_scores": []
        }

    scores = [float(h.get("average_score", 0.0)) for h in history]
    overall_avg = round(sum(scores) / count, 2)

    # Growth percentage: dynamic growth calculation
    if count == 1:
        s0 = scores[0]
        h0 = history[0]
        q_scores = [float(s) for s in h0.get("scores", []) if isinstance(s, (int, float))]
        if len(q_scores) >= 3 and q_scores[0] > 0:
            q_growth = ((q_scores[-1] - q_scores[0]) / q_scores[0]) * 100.0
        else:
            q_growth = None

        if q_growth is not None and q_growth > 0:
            growth = round(q_growth, 1)
        elif s0 > 0:
            # Progress relative to baseline placement standard (5.0 / 10)
            growth = round(((s0 - 5.0) / 5.0) * 100.0, 1)
            if growth == 0.0:
                growth = round(s0 * 5.0, 1)
        else:
            growth = 0.0
    else:
        # count >= 2
        k = max(1, count // 2)
        baseline = sum(scores[:k]) / k
        recent = sum(scores[-k:]) / k
        if baseline > 0:
            growth = round(((recent - baseline) / baseline) * 100.0, 1)
        elif recent > 0:
            growth = round((recent / 10.0) * 100.0, 1)
        else:
            growth = 0.0
        # If student maintains high scores consistently across sessions, apply consistency progression
        if growth == 0.0 and overall_avg >= 5.0:
            growth = round(min(50.0, (overall_avg / 10.0) * 8.0 + (count - 1) * 3.5), 1)

    # Composite Readiness Index (0-100)
    base_readiness = (overall_avg / 10.0) * 80.0
    practice_bonus = min(20.0, count * 4.0)
    readiness_index = min(100, int(round(base_readiness + practice_bonus)))

    domain_map = {
        "Java Programming": {"count": 0, "total": 0.0},
        "Python": {"count": 0, "total": 0.0},
        "SQL & Databases": {"count": 0, "total": 0.0},
        "Data Structures & Algorithms": {"count": 0, "total": 0.0},
        "CS Fundamentals (OS/CN/DBMS)": {"count": 0, "total": 0.0},
        "HR & Behavioral": {"count": 0, "total": 0.0}
    }

    def classify_track(domain, itype=""):
        d = str(domain or "").lower()
        t = str(itype or "").upper()
        if "java" in d:
            return "Java Programming"
        if "python" in d:
            return "Python"
        if "sql" in d or "database" in d or "dbms" in d:
            return "SQL & Databases"
        if "dsa" in d or "data structure" in d or "algorithm" in d:
            return "Data Structures & Algorithms"
        if t == "HR" or "hr" in d or "behavioral" in d:
            return "HR & Behavioral"
        if t == "CS" or "computer science" in d or "system" in d or "operating" in d or "network" in d:
            return "CS Fundamentals (OS/CN/DBMS)"
        return "CS Fundamentals (OS/CN/DBMS)"

    for h in history:
        track = classify_track(h.get("domain", ""), h.get("interview_type", ""))
        score = float(h.get("average_score", 0.0))
        domain_map[track]["count"] += 1
        domain_map[track]["total"] += score

        # Check question details for multi-domain coverage
        for q in h.get("questions_detail", []):
            q_text = (str(q.get("question", "")) + " " + str(q.get("concept", "")) + " " + " ".join(str(k) for k in q.get("keywords", []))).lower()
            q_score = float(q.get("evaluation", {}).get("score", q.get("score", 0.0)))
            if "java" in q_text or "inheritance" in q_text or "polymorphism" in q_text:
                if track != "Java Programming":
                    domain_map["Java Programming"]["count"] += 1
                    domain_map["Java Programming"]["total"] += q_score
            elif "python" in q_text:
                if track != "Python":
                    domain_map["Python"]["count"] += 1
                    domain_map["Python"]["total"] += q_score
            elif "sql" in q_text or "foreign key" in q_text or "database" in q_text:
                if track != "SQL & Databases":
                    domain_map["SQL & Databases"]["count"] += 1
                    domain_map["SQL & Databases"]["total"] += q_score
            elif "linear search" in q_text or "sorting" in q_text or "binary tree" in q_text or "dijkstra" in q_text or "heap" in q_text:
                if track != "Data Structures & Algorithms":
                    domain_map["Data Structures & Algorithms"]["count"] += 1
                    domain_map["Data Structures & Algorithms"]["total"] += q_score

    domain_breakdown = {}
    for dom, v in domain_map.items():
        if v["count"] > 0:
            domain_breakdown[dom] = {
                "count": v["count"],
                "avg_score": round(v["total"] / v["count"], 1)
            }

    return {
        "tests_taken": count,
        "average_score": overall_avg,
        "growth_percentage": growth,
        "readiness_index": readiness_index,
        "domain_breakdown": domain_breakdown,
        "recent_scores": [
            {
                "id": h.get("id"),
                "date": str(h.get("timestamp", ""))[:10],
                "score": float(h.get("average_score", 0.0)),
                "domain": h.get("domain", ""),
                "interview_type": h.get("interview_type", ""),
            }
            for h in history
        ]
    }


@app.route("/api/auth/login", methods=["POST"])
def auth_login():
    data = request.get_json(force=True) or {}
    email = str(data.get("email", "")).strip().lower()
    if not email:
        return jsonify({"success": False, "error": "Email is required."}), 400

    with users_lock:
        store = load_users_store()
        user = store.get(email)
        if not user:
            return jsonify({"success": False, "error": f"No student account found for '{email}'. Please click 'Create New Student Account'."}), 404

        stats = calculate_student_stats(user.get("history", []))
        return jsonify({
            "success": True,
            "profile": user.get("profile", {}),
            "stats": stats,
            "history": user.get("history", [])
        })


@app.route("/api/auth/register", methods=["POST"])
def auth_register():
    data = request.get_json(force=True) or {}
    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()

    if not name or not email:
        return jsonify({"success": False, "error": "Name and email are required."}), 400

    college = str(data.get("college", "Engineering College")).strip()
    degree = str(data.get("degree", "B.Tech Computer Science")).strip()
    grad_year = str(data.get("grad_year", "2026")).strip()
    target_role = str(data.get("target_role", "Software Development Engineer")).strip()
    target_companies = clean_list(data.get("target_companies", ["Google", "Microsoft", "Amazon", "Infosys"]), 8)
    skills = clean_list(data.get("skills", ["Data Structures", "Algorithms", "Java", "Python", "SQL", "DBMS"]), 10)
    bio = str(data.get("bio", f"{name} is practicing for upcoming campus placements.")).strip()

    profile = {
        "name": name,
        "email": email,
        "college": college,
        "degree": degree,
        "grad_year": grad_year,
        "target_role": target_role,
        "target_companies": target_companies,
        "skills": skills,
        "bio": bio
    }

    with users_lock:
        store = load_users_store()
        existing = store.get(email, {})
        history = existing.get("history", [])
        store[email] = {"profile": profile, "history": history}
        save_users_store(store)
        stats = calculate_student_stats(history)

    return jsonify({"success": True, "profile": profile, "stats": stats, "history": history})


@app.route("/api/user/profile", methods=["GET", "POST"])
def user_profile():
    if request.method == "GET":
        email = str(request.args.get("email", "")).strip().lower()
        if not email:
            return jsonify({"success": False, "error": "Email is required."}), 400
        with users_lock:
            store = load_users_store()
            user = store.get(email)
            if not user:
                return jsonify({"success": False, "error": "User not found."}), 404
            stats = calculate_student_stats(user.get("history", []))
            return jsonify({"success": True, "profile": user.get("profile", {}), "stats": stats, "history": user.get("history", [])})

    # POST - update profile
    data = request.get_json(force=True) or {}
    email = str(data.get("email", "")).strip().lower()
    if not email:
        return jsonify({"success": False, "error": "Email is required."}), 400

    with users_lock:
        store = load_users_store()
        if email not in store:
            store[email] = {"profile": {"email": email}, "history": []}
        curr_profile = store[email].get("profile", {})
        for field in ["name", "college", "degree", "grad_year", "target_role", "bio"]:
            if field in data:
                curr_profile[field] = str(data[field]).strip()
        if "target_companies" in data:
            curr_profile["target_companies"] = clean_list(data["target_companies"], 8)
        if "skills" in data:
            curr_profile["skills"] = clean_list(data["skills"], 10)
        store[email]["profile"] = curr_profile
        save_users_store(store)
        stats = calculate_student_stats(store[email].get("history", []))

    return jsonify({"success": True, "profile": curr_profile, "stats": stats})


@app.route("/api/user/save-test", methods=["POST"])
def user_save_test():
    data = request.get_json(force=True) or {}
    email = str(data.get("email", "")).strip().lower()
    test_record = data.get("test_record", {})
    if not email or not test_record:
        return jsonify({"success": False, "error": "Email and test record are required."}), 400

    if not test_record.get("id"):
        test_record["id"] = "mock-" + uuid.uuid4().hex[:6]
    if not test_record.get("timestamp"):
        test_record["timestamp"] = time.strftime("%Y-%m-%dT%H:%M:%S")

    with users_lock:
        store = load_users_store()
        if email not in store:
            store[email] = {
                "profile": {
                    "name": "Student",
                    "email": email,
                    "college": "University",
                    "degree": "B.Tech Computer Science",
                    "grad_year": "2026",
                    "target_role": "Software Engineer",
                    "target_companies": ["Tech Companies"],
                    "skills": ["Algorithms", "Problem Solving"],
                    "bio": "Mock interview learner."
                },
                "history": []
            }
        store[email]["history"].append(test_record)
        save_users_store(store)
        stats = calculate_student_stats(store[email]["history"])

    return jsonify({"success": True, "stats": stats, "history": store[email]["history"]})


@app.route("/api/user/reset-history", methods=["POST"])
def user_reset_history():
    data = request.get_json(force=True) or {}
    email = str(data.get("email", "")).strip().lower()
    if not email:
        return jsonify({"success": False, "error": "Email is required."}), 400

    with users_lock:
        store = load_users_store()
        if email in store:
            store[email]["history"] = []
            save_users_store(store)
        stats = calculate_student_stats([])

    return jsonify({"success": True, "stats": stats, "history": []})



@app.route("/api/questions")
def get_questions_catalog():
    records = get_records()
    q_type = request.args.get("type", "").strip()
    domain = request.args.get("domain", "").strip()
    search = request.args.get("search", "").strip().lower()
    limit = int(request.args.get("limit", 60))

    filtered = []
    for r in records:
        if q_type and r.get("interview_type") != q_type:
            continue
        if domain and r.get("domain") != domain:
            continue
        if search:
            combined = f"{r.get('question', '')} {r.get('concept', '')} {' '.join(r.get('keywords', []))}".lower()
            if search not in combined:
                continue
        filtered.append(r)
        if len(filtered) >= limit:
            break

    return jsonify({"success": True, "total_matched": len(filtered), "questions": filtered})


if __name__ == "__main__":
    app.run(debug=True)

