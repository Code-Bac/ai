# Question Generator & Question Bank (`question-generator`)

Standalone FastAPI microservice for generating curriculum-grounded Arabic assessment questions (MCQ and True/False) via any OpenAI-compatible LLM, plus the pre-generated validated curriculum question bank.

## Contents

- [`main.py`](./main.py) — FastAPI microservice implementing the exact Question Generator API contract (`GET /health`, `POST /api/v1/question-generator/generate`).
- [`tests/test_question_generator.py`](./tests/test_question_generator.py) — Unit & API contract test suite (`pytest`).
- [`questions_all.json`](./questions_all.json) — **11,571 validated Arabic questions** (UTF-8 JSON array) covering both grades:
  - 1st Secondary: 3,709 questions (Units 1–13, unit-level & lesson-level)
  - 2nd Secondary: 7,862 questions (Units 1–7, unit-level & lesson-level)
  - Types: `mcq` (4 distinct options) and `true_false` (`["صح", "خطأ"]`), validated with `correct_answer` and `explanation`.
- [`HANDOFF.md`](./HANDOFF.md) — Full question bank schema, database query patterns, and API contract notes.

## Endpoints (Default Port: `8003`)

- `POST /api/v1/question-generator/generate` — Generate 1–3 validated Arabic questions (`lesson_id`, `context` >= 50 chars, `mcq_count`, `true_false_count`, optional `difficulty`).
- `GET /health` — Service liveness and configuration check.
- `GET /docs` — Interactive OpenAPI / Swagger UI.

## Setup & Run

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in LLM_BASE_URL, LLM_API_KEY, LLM_MODEL
uvicorn main:app --host 0.0.0.0 --port 8003
```

Or on Windows, double-click `run.bat` (defaults to port `8003`; pass a custom port as the first argument).

Point `CodeBac.Backend/ai-gateway` at this service by setting `QGEN_SERVICE_URL=http://127.0.0.1:8003`.

## Run Tests

```bash
pip install pytest
python -m pytest tests/ -q
```
