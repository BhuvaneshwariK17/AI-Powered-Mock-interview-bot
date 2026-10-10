# Requirement Mapping

| Guideline requirement | Implementation |
|---|---|
| Business domain/problem | Education/EdTech interview practice |
| Minimum 4 course concepts | Prompt Engineering, RAG, Embeddings, ChromaDB, NLP preprocessing, generation controls |
| Data processing | JSON loading, whitespace normalization, missing/duplicate record removal |
| Chunking | Each short interview record is treated as one document |
| Embeddings | Ollama `nomic-embed-text` |
| Vector database | ChromaDB |
| Model integration | Ollama local LLM |
| Serving/UI | Flask + HTML/CSS/JavaScript |
| RAG | Semantic retrieval followed by prompt augmentation |
| Prompt Engineering | Role, instruction, context, constraints, structured JSON output |
| Evaluation | Precision@5, Recall@5, Hit@5, generation latency, evaluation latency, 0–10 answer score |
| Guardrails | Retrieved-context restriction, output validation, fallback behavior |
| Documentation | README + this mapping |

## Deliberately not claimed
- Fine-tuning/LoRA: not implemented.
- GAN/VAE/Diffusion: not applicable to this text interview use case.
- NER/POS/stemming/TF-IDF: not claimed as implemented.
- Formal RAGAS/TruLens: not implemented in this version.
