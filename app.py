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

from evaluation import keyword_score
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


def local_evaluation(answer, keywords):
    score = keyword_score(answer, keywords)
    answer_n = answer.lower()
    matched = [k for k in keywords if k.lower() in answer_n]
    missing = [k for k in keywords if k.lower() not in answer_n]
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
    strengths = []
    if matched:
        strengths.append("You addressed: " + ", ".join(matched[:3]) + ".")
    if len(answer.split()) >= 10:
        strengths.append("Your answer contains enough explanation to assess the key points.")
    elif answer.strip():
        strengths.append("You gave a direct response to the question.")
    suggestions = []
    if missing:
        suggestions.append("Cover the missing concepts: " + ", ".join(missing[:3]) + ".")
    suggestions.append("Add a short example or use case to make the explanation interview-ready.")
    return {
        "score": score,
        "rating": rating,
        "strengths": strengths[:2],
        "covered_concepts": matched[:6],
        "missing_concepts": missing[:6],
        "feedback": f"Instant preliminary evaluation: {len(matched)} of {len(keywords)} expected concepts were matched.",
        "suggestions": suggestions[:2],
        "interview_tip": "Use a clear structure: definition → key points → example → conclusion.",
    }


def ai_evaluation_job(job_id, question, answer, keywords, concept):
    prompt = f"""You are a placement interviewer. Evaluate this answer.
Question: {question}
Concept: {concept}
Expected concepts: {', '.join(keywords)}
Student answer: {answer}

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
        result["interview_tip"] = str(result.get("interview_tip", "Use definition → key points → example.")).strip()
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
    try:
        # Cached semantic RAG is used when available. On a fresh extraction,
        # use the local 300-record knowledge base immediately rather than
        # rebuilding embeddings or waiting for Ollama.
        retrieved = rag.search_fast(interview_type, domain, k=12)
        questions = []
        seen = set()
        for item in retrieved:
            meta = item["metadata"]
            text = item["document"].split("Question:", 1)[-1].strip()
            # Never expose RAG metadata such as Expected Concepts in the
            # interview question shown to the candidate. Keep metadata
            # internally for answer evaluation.
            if "Expected Concepts:" in text:
                text = text.split("Expected Concepts:", 1)[0].strip()
            if text and not text.endswith("?"):
                text = text.rstrip(".! ") + "?"
            if not text or text.lower() in seen:
                continue
            questions.append({"question": text, "concept": meta.get("concept", ""), "keywords": [x.strip() for x in meta.get("keywords", "").split(",") if x.strip()]})
            seen.add(text.lower())
            if len(questions) == 5:
                break
        if len(questions) < 5:
            raise RuntimeError(f"Only {len(questions)} usable questions found for {interview_type} / {domain}.")
        latency = round(time.perf_counter() - start, 3)
        return jsonify({"success": True, "questions": questions, "retrieval_count": len(retrieved), "generation_latency_seconds": latency, "mode": "RAG-fast"})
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
    if not answer:
        return jsonify({"success": False, "error": "Please enter an answer."}), 400

    # Return the useful preliminary evaluation immediately. Gemma 4 continues
    # in the background and the browser upgrades this result when ready.
    result = local_evaluation(answer, keywords)
    job_id = uuid.uuid4().hex
    with evaluation_lock:
        evaluation_jobs[job_id] = {"status": "processing"}
    threading.Thread(target=ai_evaluation_job, args=(job_id, question, answer, keywords, concept), daemon=True).start()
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


if __name__ == "__main__":
    app.run(debug=True)
