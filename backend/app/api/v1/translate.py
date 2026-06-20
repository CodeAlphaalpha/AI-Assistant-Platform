"""Translation-only API router — quick translate without saving to a conversation."""

from typing import Any, Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.core import security
from app.core.logging import get_logger
from app.db.models import User
from app.services.translation_service import (
    translate_text,
    analyze_message_with_ai,
    validate_language,
)
from app.services.ai.translation_service import SUPPORTED_LANGUAGES

logger = get_logger("translate")
router = APIRouter()


class TranslateRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=10000)
    target_language: str = Field(..., min_length=2, max_length=10)
    source_language: Optional[str] = Field(None, min_length=2, max_length=10)
    include_analysis: bool = True


class TranslateResponse(BaseModel):
    original_text: str
    translated_text: str
    source_language: Optional[str] = None
    target_language: str
    summary: Optional[str] = None
    intent: Optional[str] = None
    tone: Optional[str] = None
    action_items: list[str] = []
    suggested_replies: list[str] = []


class LanguageInfo(BaseModel):
    code: str
    name: str


@router.post("/", response_model=TranslateResponse)
async def quick_translate(
    body: TranslateRequest,
    current_user: User = Depends(security.get_current_user),
) -> Any:
    """
    Quick translate endpoint — translates text and optionally runs AI analysis.
    Does not persist to any conversation.
    """
    translated = await translate_text(
        text=body.text,
        target_language=body.target_language,
        source_language=body.source_language,
    )

    analysis = {}
    if body.include_analysis:
        analysis = await analyze_message_with_ai(
            original_text=body.text,
            translated_text=translated,
            target_language=body.target_language,
        )

    return TranslateResponse(
        original_text=body.text,
        translated_text=translated,
        source_language=body.source_language,
        target_language=body.target_language,
        summary=analysis.get("summary"),
        intent=analysis.get("intent"),
        tone=analysis.get("tone"),
        action_items=analysis.get("action_items", []),
        suggested_replies=analysis.get("suggested_replies", []),
    )


@router.get("/languages", response_model=list[LanguageInfo])
async def list_supported_languages() -> Any:
    """List all supported languages."""
    return [LanguageInfo(code=code, name=name) for code, name in SUPPORTED_LANGUAGES.items()]
