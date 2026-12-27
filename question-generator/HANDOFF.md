# CodeBac: Question Bank and Question Generator Handoff

This document explains what the Python / AI side provides and what the .NET backend needs to do with it.

Two separate things:

1. **Question bank**: `questions_all.json`. Ready-made questions that go into the database. Students read their questions from the database. No AI is involved at runtime.
2. **Question generator API**: only used when we want to create NEW questions later (they must be reviewed before students see them).

---

## 1) Question bank (`questions_all.json`)

- File: `questions_all.json` (attached separately), UTF-8 JSON array, **11571 questions**.
- Grades: first secondary = **3709**, second secondary = **7862**.
- Every item was validated: mcq has exactly 4 distinct options and `correct_answer` is one of them; true_false has options `["صح","خطأ"]` and `correct_answer` is `"صح"` or `"خطأ"`.

### Fields of each item

| Field | Type | Notes |
|---|---|---|
| `id` | int | Temporary (sequential in this file, changes on every regeneration). Please use your own identity column. |
| `grade` | string | `"first"` or `"second"` |
| `unit` | int | Unit number inside the grade |
| `lesson` | int or null | `null` = unit-level comprehensive question (unit exam pool). A number = question belongs to that lesson. |
| `chunk` | int or null | Internal, can be ignored |
| `question_type` | string | `"mcq"` or `"true_false"` |
| `question` | string | Arabic text |
| `options` | string[] | 4 strings for mcq, `["صح","خطأ"]` for true_false |
| `correct_answer` | string | Always equal to one of `options` |
| `explanation` | string | Can be empty |
| `source` | string | `"ai"` |
| `status` | string | `"approved"` for everything in this file |

### Example item (illustrative values)

```json
{
  "id": 1234,
  "grade": "first",
  "unit": 1,
  "lesson": null,
  "chunk": 1,
  "question_type": "mcq",
  "question": "ما هي الوسيلة التي تساعد في انتشار المعلومات بسهولة وتوسيع نطاقها؟",
  "options": ["البيانات", "وسائل الإعلام الجماهيرية", "المعرفة", "الوسائط المتعددة"],
  "correct_answer": "وسائل الإعلام الجماهيرية",
  "explanation": "وسائل الإعلام الجماهيرية مثل التلفزيون والصحف هي طرق انتشار المعلومات بسهولة.",
  "source": "ai",
  "status": "approved"
}
```

### Coverage right now

- Unit-level (`lesson = null`) questions exist for **all units** of both grades (first: units 1 to 13, second: units 1 to 7).
- Lesson-level questions exist for:
  - First secondary: all units 1 to 13.
  - Second secondary: unit 1 (lessons 1 to 4), unit 2 (1 to 3), unit 3 (1 to 3), unit 4 (1 to 4), unit 5 (1 to 3), unit 6 (1 to 3), unit 7 (1 to 3).
- Every unit of both grades now has lesson-level questions. More lessons may still be added later.

> For now please treat the import as **truncate and reload**. When more lessons are added a new `questions_all.json` will be sent (ids will change).

---

## 2) Suggested database table

Database type is up to you. Suggested columns:

```
Questions
- Id              (PK, identity)
- Grade           ("first" | "second")
- Unit            (int)
- Lesson          (int, NULL = unit-level)
- QuestionType    ("mcq" | "true_false")
- QuestionText    (text)
- OptionsJson     (JSON array stored as text, or a child table)
- CorrectAnswer   (text)
- Explanation     (text, nullable)
- Source          ("ai" for now, "manual" later if needed)
- Status          ("approved" | "pending" | "rejected")
- CreatedAt
```

Suggested index: `(Grade, Unit, Lesson, Status)`.

---

## 3) What students need (queries)

| Student chooses | Query |
|---|---|
| Practice a single lesson | `Grade = X AND Unit = N AND Lesson = M` |
| Comprehensive unit exam | `Grade = X AND Unit = N AND Lesson IS NULL` |

- Only `Status = 'approved'` is shown to students.
- Duplicates between lesson-level and unit-level pools are expected and fine.
- Picking N random questions for a quiz can be done in the database or in the application, as you prefer.

---

## 4) Question generator API (for creating new questions later)

Base URL (temporary, runs on a Colab GPU through a tunnel):

```
BASE_URL = https://fathers-archived-dramatic-strong.trycloudflare.com
```

The URL **changes every time the Colab session is restarted**. Please keep it in configuration, and ask for the new one when needed. Interactive docs: `{BASE_URL}/docs`. Health check: `GET {BASE_URL}/health`.

### Endpoint

```
POST {BASE_URL}/api/v1/question-generator/generate
Content-Type: application/json
```

### Request

```json
{
  "lesson_id": "optional string, echoed back in the response",
  "context": "lesson text (at least 50 characters)",
  "mcq_count": 2,
  "true_false_count": 1
}
```

Rules:

- `mcq_count`: 0 to 3 (default 2). `true_false_count`: 0 to 3 (default 1).
- **Total per request: 1 to 3 questions**, otherwise the API returns HTTP 422 immediately.
- `context` is the lesson text. Long text is split internally into chunks.

### Response (HTTP 200)

```json
{
  "lesson_id": "string or null",
  "questions": [
    {
      "question_type": "mcq",
      "question": "...",
      "options": ["...", "...", "...", "..."],
      "correct_answer": "...",
      "explanation": "..."
    },
    {
      "question_type": "true_false",
      "question": "...",
      "options": ["صح", "خطأ"],
      "correct_answer": "صح",
      "explanation": "..."
    }
  ]
}
```

JSON property names are snake_case.

### Important notes

- **Slow:** the model generates one question at a time, roughly 10 to 30 seconds per question. Use an HTTP timeout of at least 100 seconds and keep requests at 3 questions or fewer. The tunnel may cut requests that run longer than about 100 seconds. Send several requests if you need more questions.
- **Can return fewer questions than requested:** invalid or duplicate questions are discarded after 3 attempts. This is not an error.
- **Quality:** generated questions can contain mistakes. Save them with `Status = 'pending'`, review, then approve.
- **Availability:** the generator only works while the Colab notebook is running. The question bank (section 1) does not depend on it.
- **No authentication** on the tunnel for now. Please do not share the URL outside the team.

### C# example (illustrative)

```csharp
using System.Net.Http.Json;

var http = new HttpClient
{
    BaseAddress = new Uri(baseUrl),          // from configuration
    Timeout = TimeSpan.FromSeconds(120)
};

var body = new
{
    lesson_id = "unit1_lesson2",
    context = lessonText,
    mcq_count = 2,
    true_false_count = 1
};

var response = await http.PostAsJsonAsync("/api/v1/question-generator/generate", body);
response.EnsureSuccessStatusCode();
var json = await response.Content.ReadAsStringAsync();
// Deserialize with snake_case property names (question_type, correct_answer, ...)
```

---

## Summary of what is needed from the .NET side

1. Create the `Questions` table and import `questions_all.json` (truncate and reload).
2. Build the student-facing endpoints (by grade / unit / lesson, approved only).
3. Optional: a call to the generator API that stores the returned questions as `pending`, plus a simple review screen to approve or reject them.
