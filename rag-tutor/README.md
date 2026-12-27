# RAG Tutor (`rag-tutor`)

Curriculum-grounded Retrieval-Augmented Generation (RAG) AI Tutor for Egyptian Baccalaureate Computer Science & ICT students (1st & 2nd Secondary).

## Features

- **Dense Semantic Retrieval (`rag.py`):** Embeds textbook chunks (`chunks.json`) using `intfloat/multilingual-e5-base` with precomputed vector cache (`vectors_9606d2a1c9.npy`).
- **Strict Curriculum Grounding (`tutor_service.py`):** Answers strictly from retrieved textbook excerpts, cites page numbers, refuses out-of-scope queries (`in_scope: false`), and gives Socratic hints instead of complete homework solutions.
- **Provider-Agnostic LLM Client (`llm_client.py`):** Works with any OpenAI-compatible endpoint (Gemini, Groq, OpenRouter, Ollama, etc.).

## Endpoints (Default Port: `8000`)

- `POST /tutor/ask` — Ask a curriculum question with optional `lesson`, `selected_text`, and `history` (last 6 messages).
- `GET /lessons` — Returns units and lesson titles in textbook order for both grades.
- `GET /docs` — Interactive OpenAPI / Swagger UI.

## Setup & Run

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in LLM_BASE_URL, LLM_API_KEY, LLM_MODEL
uvicorn tutor_service:app --host 0.0.0.0 --port 8000
```

Or on Windows, double-click `run.bat` (defaults to port `8000`; pass a custom port as the first argument).

> First launch downloads `intfloat/multilingual-e5-base` from Hugging Face into the local cache.
