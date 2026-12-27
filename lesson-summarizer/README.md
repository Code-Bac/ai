# Lesson Summarizer (`lesson-summarizer`)

Textbook PDF lesson summarization service powered by `pypdf` and Google Gemini structured JSON output.

## Features

- Extracts text from validated page ranges of official Egyptian curriculum textbook PDFs:
  - `ICT_AR__Sec1_Tr1.pdf` (default — 1st Secondary ICT)
  - `Programming-ArtificialIntelligence-Ar-EB-part1_compressed.pdf` (2nd Secondary Part 1)
  - `Programming-ArtificialIntelligence-Ar-EB-part2_compressed.pdf` (2nd Secondary Part 2)
- Enforces strict filename allowlisting to prevent path traversal.
- Returns schema-validated JSON (`lesson_title`, `summary`, `main_points`, `key_concepts`).

## Endpoints (Default Port: `8002`)

- `POST /api/ai/summarize-pdf` — Summarize a lesson from a textbook page range (`subject`, `unit`, `lesson_title`, `start_page`, `end_page`, optional `pdf_file`).
- `GET /health` — Service liveness check.
- `GET /docs` — Interactive OpenAPI / Swagger UI.

## Setup & Run

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in GEMINI_API_KEY
uvicorn main:app --host 0.0.0.0 --port 8002
```

Or on Windows, double-click `run.bat` (defaults to port `8002`; pass a custom port as the first argument).
