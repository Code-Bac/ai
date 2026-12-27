# AI Code Reviewer (`code-reviewer`)

Static LLM-powered code reviewer and Socratic hint service for student programming exercises. Reads and analyzes code without executing it.

## Features

- **Zero Code Execution:** Uses Python's built-in `ast.parse` for deterministic Python syntax checking plus LLM reasoning.
- **Pedagogical Feedback:** Returns structured JSON (`looks_correct`, `feedback`, `suggestions`, `syntax_error`), giving hints rather than full solutions when code is incorrect.
- **Lightweight Runtime:** Does not require `torch` or embedding models.

## Endpoints (Default Port: `8001`)

- `POST /review` — Review student code (`code`, optional `task`, `language`, `reply_language`: `"ar"` | `"en"`).
- `GET /docs` — Interactive OpenAPI / Swagger UI.

## Setup & Run

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in LLM_BASE_URL, LLM_API_KEY, LLM_MODEL
uvicorn review_service:app --host 0.0.0.0 --port 8001
```

Or on Windows, double-click `run.bat` (defaults to port `8001`; pass a custom port as the first argument).
