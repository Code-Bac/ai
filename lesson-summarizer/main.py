import os
from pathlib import Path
from typing import List, Optional
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from pypdf import PdfReader

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("تحذير: مفتاح GEMINI_API_KEY غير موجود في ملف البيئة .env")

client = genai.Client(api_key=api_key)

app = FastAPI(
    title="CodeBac AI Service",
    version="0.2.1",
)

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_PDF_FILE = "ICT_AR__Sec1_Tr1.pdf"
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

ALLOWED_PDFS = {
    "ICT_AR__Sec1_Tr1.pdf",
    "Programming-ArtificialIntelligence-Ar-EB-part1_compressed.pdf",
    "Programming-ArtificialIntelligence-Ar-EB-part2_compressed.pdf",
}


class LessonRequest(BaseModel):
    subject: str = "البرمجة والذكاء الاصطناعي"
    unit: str
    lesson_title: str
    start_page: int = Field(ge=1)
    end_page: int = Field(ge=1)
    pdf_file: Optional[str] = Field(
        default=None,
        description="اسم ملف الـ PDF. اتركه فارغاً لاستخدام ICT_AR__Sec1_Tr1.pdf الافتراضي.",
    )


class Terminology(BaseModel):
    term: str
    definition: str


class LessonSummaryResponse(BaseModel):
    lesson_title: str
    summary: str
    main_points: List[str]
    key_concepts: List[Terminology]


def resolve_pdf_path(pdf_file: Optional[str]) -> Path:
    selected_name = pdf_file or DEFAULT_PDF_FILE
    clean_name = Path(selected_name).name

    if clean_name != selected_name or clean_name not in ALLOWED_PDFS:
        raise HTTPException(
            status_code=400,
            detail="اسم ملف الـ PDF غير معروف أو غير مسموح به.",
        )

    pdf_path = BASE_DIR / clean_name
    if not pdf_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"الملف '{clean_name}' غير موجود في مجلد المشروع.",
        )

    return pdf_path


def extract_text_from_pdf(pdf_path: Path, start_page: int, end_page: int) -> str:
    if start_page > end_page:
        raise HTTPException(
            status_code=400,
            detail="رقم صفحة البداية يجب أن يكون أقل من أو يساوي صفحة النهاية.",
        )

    reader = PdfReader(str(pdf_path))
    total_pages = len(reader.pages)

    if start_page < 1 or end_page > total_pages:
        raise HTTPException(
            status_code=400,
            detail=f"الصفحات غير صالحة. الملف يحتوي على {total_pages} صفحة.",
        )

    pages_text = []
    for page_num in range(start_page - 1, end_page):
        page_text = reader.pages[page_num].extract_text()
        if page_text and page_text.strip():
            pages_text.append(page_text.strip())

    return "\n\n".join(pages_text)


@app.post("/api/ai/summarize-pdf", response_model=LessonSummaryResponse)
async def summarize_lesson_from_pdf(data: LessonRequest):
    try:
        pdf_path = resolve_pdf_path(data.pdf_file)
        raw_content = extract_text_from_pdf(pdf_path, data.start_page, data.end_page)

        if not raw_content.strip():
            raise HTTPException(
                status_code=400,
                detail="لم يتم العثور على نص قابل للقراءة في هذه الصفحات.",
            )

        system_instruction = (
            "أنت مساعد تعليمي لمنصة CodeBac لمنهج الحاسب الآلي والبرمجة في مصر. "
            "اعتمد فقط على النص المرفق من الكتاب المدرسي ولا تضف معلومات خارج المنهج. "
            "اجعل الشرح واضحاً ومناسباً للطلاب."
        )

        prompt = (
            f"المادة: {data.subject}\n"
            f"الوحدة: {data.unit}\n"
            f"عنوان الدرس: {data.lesson_title}\n\n"
            f"النص المستخرج من الكتاب:\n{raw_content}"
        )

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                response_mime_type="application/json",
                response_schema=LessonSummaryResponse,
            ),
        )

        if not response.text:
            raise HTTPException(
                status_code=502,
                detail="لم يُرجع نموذج الذكاء الاصطناعي نصاً.",
            )

        return LessonSummaryResponse.model_validate_json(response.text)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"حدث خطأ أثناء توليد الملخص بالذكاء الاصطناعي: {str(e)}",
        )


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "CodeBac AI Service with Gemini"}