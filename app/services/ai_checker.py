import asyncio
import json
import re
import warnings
from difflib import SequenceMatcher

from google import genai
from google.genai import types
from pydantic import BaseModel, Field, ValidationError

from app.config import get_settings
from app.schemas import AiFeedback


SYSTEM_PROMPT = (
    "Ты экзаменационный ассистент. Сравни ответ студента с эталонным ответом. "
    "Оцени ответ по шкале от 0 до 10. Укажи сильные стороны, ошибки и "
    "рекомендации по улучшению. Верни только JSON."
)


class GeminiFeedback(BaseModel):
    """Raw Gemini response schema required by the project task."""

    score: int = Field(..., ge=0, le=10)
    strengths: list[str] = Field(default_factory=list)
    mistakes: list[str] = Field(default_factory=list)
    feedback: str = ""


def _extract_json(text: str) -> dict:
    """Extract a JSON object even if a model accidentally adds surrounding text."""

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))


def _build_user_prompt(question: str, reference_answer: str, student_answer: str) -> str:
    return json.dumps(
        {
            "question": question,
            "reference_answer": reference_answer,
            "student_answer": student_answer,
            "response_rules": [
                "score должен быть целым числом от 0 до 10",
                "strengths содержит сильные стороны ответа",
                "mistakes содержит ошибки и существенные пропуски",
                "feedback содержит рекомендации по улучшению и итоговый комментарий",
            ],
            "required_json_shape": {
                "score": 0,
                "strengths": [],
                "mistakes": [],
                "feedback": "",
            },
        },
        ensure_ascii=False,
    )


async def check_answer(question: str, reference_answer: str, student_answer: str) -> AiFeedback:
    settings = get_settings()

    if not settings.gemini_api_key:
        return _check_locally(reference_answer, student_answer)

    last_error = None

    for attempt in range(3):
        try:
            return await _check_with_gemini(
                question,
                reference_answer,
                student_answer,
            )
        except Exception as exc:
            last_error = exc

            if attempt < 2:
                await asyncio.sleep(2 ** attempt)
                continue

    warnings.warn(
        f"Gemini failed after retries: {last_error}",
        RuntimeWarning,
        stacklevel=2,
    )

    return _check_locally(reference_answer, student_answer)


async def _check_with_gemini(question: str, reference_answer: str, student_answer: str) -> AiFeedback:
    """Call Gemini through the official Google Gen AI SDK."""

    return await asyncio.to_thread(_check_with_gemini_sync, question, reference_answer, student_answer)


def _check_with_gemini_sync(question: str, reference_answer: str, student_answer: str) -> AiFeedback:
    settings = get_settings()
    client = genai.Client(api_key=settings.gemini_api_key)
    response = client.models.generate_content(
        model=settings.gemini_model,
        contents=_build_user_prompt(question, reference_answer, student_answer),
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            response_mime_type="application/json",
            response_schema=GeminiFeedback,
            temperature=0.2,
        ),
    )

    raw_feedback = response.parsed
    if isinstance(raw_feedback, GeminiFeedback):
        gemini_feedback = raw_feedback
    else:
        try:
            gemini_feedback = GeminiFeedback.model_validate(raw_feedback)
        except ValidationError:
            gemini_feedback = GeminiFeedback.model_validate(_extract_json(response.text or ""))

    return _adapt_gemini_feedback(gemini_feedback)


def _adapt_gemini_feedback(feedback: GeminiFeedback) -> AiFeedback:
    """Convert Gemini's 0..10 result into the current frontend's 0..100 shape."""

    strengths_text = "Сильные стороны: " + "; ".join(feedback.strengths) if feedback.strengths else ""
    final_comment = "\n\n".join(part for part in [strengths_text, feedback.feedback] if part)

    return AiFeedback(
        score=feedback.score * 10,
        errors=feedback.mistakes,
        missing_info=[],
        recommendations=[feedback.feedback] if feedback.feedback else [],
        final_comment=final_comment or "Ответ проверен Gemini.",
    )


def _check_locally(reference_answer: str, student_answer: str) -> AiFeedback:
    """Small offline checker so the project works without API keys during setup."""

    ratio = SequenceMatcher(None, reference_answer.lower(), student_answer.lower()).ratio()
    reference_words = {word for word in re.findall(r"[a-zа-яё0-9]{4,}", reference_answer.lower())}
    student_words = {word for word in re.findall(r"[a-zа-яё0-9]{4,}", student_answer.lower())}
    covered = len(reference_words & student_words) / max(1, len(reference_words))
    score = round((ratio * 0.35 + covered * 0.65) * 100)

    missing_words = sorted(reference_words - student_words)[:8]
    errors = [] if score >= 70 else ["Ответ недостаточно близок к эталону или раскрывает тему неполно."]
    recommendations = [
        "Добавьте ключевые определения и причинно-следственные связи.",
        "Сравните свой ответ с эталоном и уточните пропущенные термины.",
    ]

    return AiFeedback(
        score=score,
        errors=errors,
        missing_info=[f"Не раскрыты ключевые элементы: {', '.join(missing_words)}"] if missing_words else [],
        recommendations=recommendations,
        final_comment="Демонстрационная проверка без Gemini. Укажите GEMINI_API_KEY в .env для проверки через ИИ.",
    )
