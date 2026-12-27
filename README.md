# CodeBac AI Services

Consolidated repository for all CodeBac AI microservices, retrieval assets, and curriculum question datasets.

## Repository Structure

| Module | Technical Role | Stack / Model | Default Port | Key Endpoints |
|---|---|---|---|---|
| [`rag-tutor/`](./rag-tutor) | Curriculum-grounded RAG AI Tutor (Grades 1 & 2) | FastAPI, `intfloat/multilingual-e5-base`, OpenAI-compatible LLM | `8000` | `POST /tutor/ask`, `GET /lessons` |
| [`code-reviewer/`](./code-reviewer) | Static Student Code Reviewer & Socratic Hint Engine | FastAPI, Python `ast`, OpenAI-compatible LLM | `8001` | `POST /review` |
| [`lesson-summarizer/`](./lesson-summarizer) | Textbook PDF Lesson Summarizer | FastAPI, `pypdf`, Google Gemini (`google-genai`) | `8002` | `POST /api/ai/summarize-pdf`, `GET /health` |
| [`question-generator/`](./question-generator) | Curriculum Question Generator Service & Validated Question Bank | FastAPI, OpenAI-compatible LLM + 11,571 validated items (`questions_all.json`) | `8003` | `POST /api/v1/question-generator/generate`, `GET /health` |

## Architecture & Integration

Each standalone service runs independently and is consumed by the backend through `CodeBac.Backend/ai-gateway`:

- `TUTOR_SERVICE_URL=http://127.0.0.1:8000` -> [`rag-tutor/`](./rag-tutor)
- `REVIEW_SERVICE_URL=http://127.0.0.1:8001` -> [`code-reviewer/`](./code-reviewer)
- `SUMMARY_SERVICE_URL=http://127.0.0.1:8002` -> [`lesson-summarizer/`](./lesson-summarizer)
- `QGEN_SERVICE_URL=http://127.0.0.1:8003` -> [`question-generator/`](./question-generator)

## Quick Start

Each runnable service has its own `.env.example`, `requirements.txt`, `run.bat` (Windows), and `README.md`.

```bash
# Example: start any service (replace <module> and <port>)
cd rag-tutor
python -m venv .venv
# Activate .venv, then:
pip install -r requirements.txt
cp .env.example .env   # fill in API credentials
uvicorn tutor_service:app --host 0.0.0.0 --port 8000
```

> **Security:** Never commit `.env` files or API keys. Only `.env.example` templates are tracked in Git.

## License

MIT License — see [LICENSE](./LICENSE).
