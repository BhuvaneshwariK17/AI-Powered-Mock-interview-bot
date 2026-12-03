# PrepAI — AI-Powered Mock Interview & Placement Portal

PrepAI is an intelligent, full-stack mock interview platform designed to prepare students for campus placements and top technical company interviews. It integrates **Retrieval-Augmented Generation (RAG)** over a comprehensive question knowledge base with a **local Large Language Model (Ollama / Gemma)** for real-time interview evaluation, behavioral scoring (STAR method), and student progress analytics.

---

## 🔑 Demo Student Credentials

The application uses passwordless student email sign-in:

| Field | Demo Credential | Alternative |
|---|---|---|
| **Email Address** | `demo@student.edu` | `sample@student.edu` |
| **Password** | *None required* | *None required* |
| **Candidate Name** | Aarav Sharma | Aarav Sharma |
| **Degree & College** | B.Tech CSE — National Institute of Technology (2026) | Same |
| **Target Role** | Software Development Engineer (SDE-1) | Same |
| **Pre-loaded Sessions** | **5 Completed Tests** (CS, DSA, SQL, Java, HR) | Same |

> **How to Sign In:**
> 1. Launch the web application and click **Switch** or the user pill in the top-right header.
> 2. Enter `demo@student.edu` in the **Student Email Address** field.
> 3. Click **Sign In to Dashboard**. All analytics, readiness scores, domain progress bars, and past interview logs will load instantly.

---

## 🚀 Key Features

* **Multi-Domain Practice Tracks:**
  * **CS Fundamentals:** Operating Systems, Computer Networks, DBMS, System Design, and Security.
  * **Technical Programming:** Data Structures & Algorithms (DSA), Java, Python, and SQL.
  * **HR & Behavioral:** Behavioral questions evaluated using the **STAR methodology** (Situation, Task, Action, Result) with answer-concept criteria rather than question-keyword matching.
* **Dual-Stage Answer Evaluation:**
  * **Stage 1 (Instant):** High-speed preliminary concept matching with support for synonyms, stems, and multi-word phrases.
  * **Stage 2 (Background AI):** Asynchronous evaluation powered by a local LLM (Gemma via Ollama) generating tailored strengths, missing points, and actionable interview tips without blocking the UI.
* **Student Performance Dashboard:**
  * **Placement Readiness Index:** Dynamic 0–100% composite score based on consistency, test volume, and domain breadth.
  * **Growth Analytics:** Longitudinal score tracking and progression trends.
  * **Domain Mastery Bars:** Visual skill tracking across 6 distinct tracks (Java, Python, SQL, DSA, CS Fundamentals, HR).
  * **Session Review Modal:** Detailed question-by-question breakdown of past interviews with candidate answers and evaluator feedback.
* **Speech-to-Text Support:** Integrated Web Speech API microphone for realistic verbal interview practice.

---

## 🏗️ System Architecture

```text
[ Question Knowledge Base (data/questions.json) ]
                     │
                     ▼
             [ Preprocessing ]
                     │
                     ▼
          [ ChromaDB Vector Store ]
                     │
         Semantic Search / Diversity Filter
                     │
                     ▼
        [ 5-Question Interview Session ]
                     │
             Candidate Response
                     │
        ┌────────────┴────────────┐
        ▼                         ▼
[ Instant Concept Match ]  [ Background Gemma LLM ]
 (Synonyms & Stems)         (STAR Framework / Deep Feedback)
        └────────────┬────────────┘
                     ▼
      [ Scoring & Student Analytics ]
                     │
                     ▼
  [ users_store.json & Interactive Web UI ]
```

---

## 📦 Prerequisites

1. **Python 3.10+**
2. **Ollama** installed and running locally ([ollama.com](https://ollama.com/))
3. Required Ollama models:
   * **Embedding Model:** `nomic-embed-text`
   * **Chat/Evaluation Model:** `gemma4:latest` (or `gemma:7b`, `gemma:2b`, `llama3:8b`)

---

## 🛠️ Installation & Setup

### 1. Clone & Navigate to Project Directory

```powershell
cd c:\Users\HP\Downloads\AI-Mock-Interview-Bot-Final123
```

### 2. Create and Activate Virtual Environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 4. Pull Required Ollama Models

Make sure the Ollama desktop service is running, then run:

```powershell
ollama pull nomic-embed-text
ollama pull gemma4:latest
```

*(Note: You can configure any available Ollama model via environment variables.)*

### 5. Start the Application

```powershell
python app.py
```

Open your browser and navigate to:
```text
http://127.0.0.1:5000
```

---

## ⚙️ Environment Variables (Optional)

You can customize the models and service URLs if needed:

| Variable | Default Value | Description |
|---|---|---|
| `OLLAMA_MODEL` | `gemma4:latest` | Local LLM used for deep answer evaluation |
| `OLLAMA_EMBED_MODEL` | `nomic-embed-text` | Embedding model for vector similarity |
| `OLLAMA_URL` | `http://localhost:11434` | Ollama service endpoint |

In Windows PowerShell:
```powershell
$env:OLLAMA_MODEL="gemma4:latest"
$env:OLLAMA_URL="http://localhost:11434"
python app.py
```

---

## 📡 REST API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Web UI single-page dashboard and interview portal |
| `GET` | `/health` | Verifies Ollama connectivity and ChromaDB status |
| `GET` | `/metadata` | Returns total questions count and domain breakdown |
| `POST` | `/start-interview` | Retrieves 5 non-repeating, diverse interview questions |
| `POST` | `/evaluate-answer` | Evaluates answer (instant preliminary + schedules LLM task) |
| `GET` | `/evaluation-status/<job_id>` | Checks status of background LLM evaluation |
| `POST` | `/api/auth/login` | Authenticates student email and loads test history & stats |
| `POST` | `/api/auth/register` | Registers a new student account (starts fresh with 0 tests) |
| `GET` | `/api/user/profile?email=...` | Retrieves user profile, computed stats, and test history |
| `POST` | `/api/user/profile` | Updates candidate profile (college, target role, skills, etc.) |
| `POST` | `/api/user/history` | Saves completed mock interview session to student history |
| `POST` | `/api/user/reset` | Clears mock test history for the current account |
| `POST` | `/build-index` | Re-indexes question collection in ChromaDB |

---

## 📂 Project Structure

```text
├── app.py                      # Flask backend, auth, APIs, and background jobs
├── evaluation.py               # Keyword scoring, concept synonym matching, and metrics
├── preprocess.py               # Text cleaning, normalization, and RAG document formatting
├── rag.py                      # ChromaDB vector store and semantic question retrieval
├── requirements.txt            # Python dependencies
├── data/
│   ├── questions.json          # 400 curated interview questions (CS, Technical, HR)
│   └── users_store.json        # Persistent student profiles, statistics, and test history
├── static/
│   ├── script.js               # Frontend controller, charts, timer, and state management
│   └── style.css               # Modern responsive styling (Dark/Light theme)
└── templates/
    └── index.html              # Single-page UI with Dashboard, Interview, and Profile tabs
```

---

## 💡 Viva & Project Defense Guide

* **RAG vs. Fine-Tuning:**
  * *Accurate statement:* "We use the curated 300-question dataset as an external grounded knowledge base using ChromaDB and `nomic-embed-text`. The LLM is **not** fine-tuned on the dataset; instead, RAG prevents hallucinations and guarantees that questions reflect real campus placement standards."
* **Hybrid Evaluation Architecture:**
  * "To ensure a smooth, lag-free user experience on consumer hardware, answer evaluation uses a two-tier strategy: an instant concept-and-synonym preliminary score returned in under 50ms, followed by an asynchronous background evaluation job by Gemma 4 that provides deep qualitative feedback without freezing the UI."
* **Behavioral / HR Scoring:**
  * "HR questions are evaluated on demonstrated answer criteria and competencies (e.g., STAR framework, accountability, measurable impact) rather than checking if the candidate repeated words from the question prompt."
