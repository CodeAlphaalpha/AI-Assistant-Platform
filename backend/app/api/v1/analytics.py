"""Analytics API router — dashboard stats and usage insights."""

from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
from pydantic import BaseModel

from app.core import security
from app.core.logging import get_logger
from app.db.database import get_db
from app.db.models import User, Conversation, Message, Meeting, Document

logger = get_logger("analytics")
router = APIRouter()


class DashboardStats(BaseModel):
    total_translations: int = 0
    total_conversations: int = 0
    total_voice_sessions: int = 0
    total_documents: int = 0
    total_meetings: int = 0
    languages_used: list[str] = []


class LanguageUsage(BaseModel):
    language: str
    count: int


@router.get("/dashboard", response_model=DashboardStats)
async def get_dashboard_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(security.get_current_user),
) -> Any:
    """Get aggregated dashboard statistics for the current user."""
    user_id = current_user.id

    # Count conversations
    conv_result = await db.execute(
        select(func.count(Conversation.id)).filter(Conversation.user_id == user_id)
    )
    total_conversations = conv_result.scalar() or 0

    # Count total messages (translations)
    msg_result = await db.execute(
        select(func.count(Message.id))
        .join(Conversation, Message.conversation_id == Conversation.id)
        .filter(Conversation.user_id == user_id)
    )
    total_translations = msg_result.scalar() or 0

    # Count meetings
    meet_result = await db.execute(
        select(func.count(Meeting.id)).filter(Meeting.user_id == user_id)
    )
    total_meetings = meet_result.scalar() or 0

    # Count documents
    doc_result = await db.execute(
        select(func.count(Document.id)).filter(Document.user_id == user_id)
    )
    total_documents = doc_result.scalar() or 0

    # Unique target languages used
    lang_result = await db.execute(
        select(Message.target_lang)
        .join(Conversation, Message.conversation_id == Conversation.id)
        .filter(Conversation.user_id == user_id, Message.target_lang.isnot(None))
        .distinct()
    )
    languages_used = [row[0] for row in lang_result.all()]

    return DashboardStats(
        total_translations=total_translations,
        total_conversations=total_conversations,
        total_voice_sessions=total_meetings,  # meetings double as voice sessions for now
        total_documents=total_documents,
        total_meetings=total_meetings,
        languages_used=languages_used,
    )


@router.get("/languages", response_model=list[LanguageUsage])
async def get_language_usage(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(security.get_current_user),
) -> Any:
    """Get language usage breakdown for the current user."""
    result = await db.execute(
        select(Message.target_lang, func.count(Message.id).label("count"))
        .join(Conversation, Message.conversation_id == Conversation.id)
        .filter(Conversation.user_id == current_user.id, Message.target_lang.isnot(None))
        .group_by(Message.target_lang)
        .order_by(func.count(Message.id).desc())
    )

    return [LanguageUsage(language=row[0], count=row[1]) for row in result.all()]
