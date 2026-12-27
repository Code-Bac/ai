# Question Generator & Question Bank (`question-generator`)

Pre-generated validated curriculum question bank and API specification for on-demand question generation.

## Contents

- [`questions_all.json`](./questions_all.json) — **11,571 validated Arabic questions** (UTF-8 JSON array) covering both grades:
  - 1st Secondary: 3,709 questions (Units 1–13, unit-level & lesson-level)
  - 2nd Secondary: 7,862 questions (Units 1–7, unit-level & lesson-level)
  - Types: `mcq` (4 distinct options) and `true_false` (`["صح", "خطأ"]`), all validated with `correct_answer` and `explanation`.
- [`HANDOFF.md`](./HANDOFF.md) — Full JSON schema, suggested database table & query patterns, and the `POST /api/v1/question-generator/generate` API contract.
