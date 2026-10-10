# AI-Powered Mock Interview Bot — Final RAG Version

## Project domain
Education / EdTech

## Main course concepts implemented
1. Prompt Engineering
2. Retrieval-Augmented Generation (RAG)
3. Embeddings
4. Vector Database (ChromaDB)
5. NLP/Text preprocessing
6. Generation hyperparameters
7. Quantitative retrieval and latency evaluation
8. Hallucination mitigation / grounding
9. Local LLM serving through Ollama

## Architecture

Dataset → preprocessing → embeddings → ChromaDB → retrieval → prompt augmentation → Ollama LLM → question generation → student answer → AI evaluation → Flask UI

## Dataset
`data/questions.json` contains 300 interview records:
- 100 CS
- 100 HR
- 100 Technical
- Technical domains: Java, Python, SQL, DSA

The dataset is a knowledge base for RAG. The LLM is NOT fine-tuned on the dataset.

## Prerequisites
- Python 3.10+
- Ollama installed and running
- A chat model available in Ollama
- `nomic-embed-text` available for embeddings

## 1. Create environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 2. Pull the embedding model

```powershell
ollama pull nomic-embed-text
```

## 3. Choose a chat model

The default is:

```text
gemma3:4b
```

If you already have another model such as `gemma4`, set it before starting Flask:

```powershell
$env:OLLAMA_MODEL="gemma4"
```

Check installed models:

```powershell
ollama list
```

## 4. Start the application

```powershell
python app.py
```

Open:

http://127.0.0.1:5000

## 5. First run

The first interview request automatically builds the ChromaDB index. This may take some time because the 300 records are embedded.

If you want to build it manually:

```powershell
Invoke-RestMethod -Method POST http://127.0.0.1:5000/build-index
```

## 6. Retrieval evaluation

After the index is built:

```powershell
python evaluate_retrieval.py
```

This reports:
- Precision@5
- Recall@5
- Hit@5

## API endpoints

- `GET /` — web UI
- `GET /health` — system health
- `GET /metadata` — dataset statistics
- `POST /build-index` — rebuild ChromaDB
- `POST /start-interview` — RAG retrieval + 5-question generation
- `POST /evaluate-answer` — AI answer evaluation

## Environment variables

Optional:

```powershell
$env:OLLAMA_MODEL="gemma3:4b"
$env:OLLAMA_EMBED_MODEL="nomic-embed-text"
$env:OLLAMA_URL="http://localhost:11434"
```

## Guardrails

The question-generation prompt tells the model to:
- use only retrieved concepts
- stay within the selected interview type/domain
- avoid unrelated concepts
- return structured JSON

A fallback uses retrieved questions if the LLM times out or returns invalid JSON.

Answer evaluation also has a local keyword-based fallback.

## Important viva statement

Do NOT say:
> "We trained Gemma using 300 questions."

Say:
> "We use the 300-question dataset as an external knowledge base for RAG. The local LLM is not fine-tuned on this dataset."

## Suggested project explanation

The system addresses interview-practice limitations by combining RAG and Generative AI. Interview records are cleaned and embedded into ChromaDB. Relevant records are retrieved based on the student's selected interview type and domain. The retrieved context is inserted into a structured prompt, and the local LLM generates five interview questions. Student responses are then evaluated by the LLM for correctness, relevance, clarity and completeness. The application returns scores and personalized feedback through a Flask web interface.


## Performance design note
The interview-start step uses RAG retrieval directly to select five relevant questions instead of asking the local Gemma 4 model to rewrite/generate five questions. This keeps the interview responsive on CPU-constrained machines. Gemma 4 remains the Generative AI component for detailed answer evaluation and personalized feedback.

## Final Fast Interactive Architecture
- RAG semantic retrieval is precomputed when the index is rebuilt, so live question delivery does not call the embedding model.
- Gemma 4 is retained for intelligent answer evaluation.
- Evaluation uses a compact structured-output prompt and bounded generation for faster local inference.
- Interview questions are normalized to end with `?` in the UI.

After changing the question dataset, rebuild once with:
`python -c "from rag import RAGStore; print(RAGStore().rebuild())"`
