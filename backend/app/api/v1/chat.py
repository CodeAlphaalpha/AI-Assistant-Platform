"""Chat & Conversation API router."""

from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, desc

from app.core import security
from app.core.logging import get_logger
from app.db.database import get_db
from app.db.models import User, Conversation, Message
from app.schemas.conversation import (
    ConversationCreate,
    ConversationUpdate,
    ConversationResponse,
    ConversationWithMessages,
    MessageCreate,
    MessageResponse,
)
from app.services.translation_service import translate_text, analyze_message_with_ai
from app.core.cache import cache

logger = get_logger("chat")
router = APIRouter()


# ── Conversations CRUD ───────────────────────────────────────────

@router.get("/conversations", response_model=list[ConversationResponse])
async def list_conversations(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    archived: bool = False,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(security.get_current_user),
) -> Any:
    """List all conversations for the current user."""
    query = (
        select(Conversation)
        .filter(Conversation.user_id == current_user.id, Conversation.is_archived == archived)
        .order_by(desc(Conversation.updated_at))
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/conversations", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
async def create_conversation(
    body: ConversationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(security.get_current_user),
) -> Any:
    """Create a new conversation."""
    conversation = Conversation(
        user_id=current_user.id,
        title=body.title,
        source_lang=body.source_lang,
        target_lang=body.target_lang,
    )
    db.add(conversation)
    await db.commit()
    await db.refresh(conversation)
    logger.info(f"Conversation created: {conversation.id} by user {current_user.id}")
    return conversation


@router.get("/conversations/{conversation_id}", response_model=ConversationWithMessages)
async def get_conversation(
    conversation_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(security.get_current_user),
) -> Any:
    """Get a conversation with all its messages."""
    result = await db.execute(
        select(Conversation)
        .filter(Conversation.id == conversation_id, Conversation.user_id == current_user.id)
    )
    conversation = result.scalars().first()
    if not conversation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    messages_result = await db.execute(
        select(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.created_at)
    )
    messages = messages_result.scalars().all()

    return ConversationWithMessages(
        **{c.key: getattr(conversation, c.key) for c in Conversation.__table__.columns},
        messages=messages,
    )


@router.patch("/conversations/{conversation_id}", response_model=ConversationResponse)
async def update_conversation(
    conversation_id: UUID,
    body: ConversationUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(security.get_current_user),
) -> Any:
    """Update a conversation's title or archive status."""
    result = await db.execute(
        select(Conversation)
        .filter(Conversation.id == conversation_id, Conversation.user_id == current_user.id)
    )
    conversation = result.scalars().first()
    if not conversation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    if body.title is not None:
        conversation.title = body.title
    if body.is_archived is not None:
        conversation.is_archived = body.is_archived

    await db.commit()
    await db.refresh(conversation)
    return conversation


@router.delete("/conversations/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(
    conversation_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(security.get_current_user),
) -> None:
    """Delete a conversation and all its messages."""
    result = await db.execute(
        select(Conversation)
        .filter(Conversation.id == conversation_id, Conversation.user_id == current_user.id)
    )
    conversation = result.scalars().first()
    if not conversation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    await db.delete(conversation)
    await db.commit()
    logger.info(f"Conversation deleted: {conversation_id}")


# ── Messages ─────────────────────────────────────────────────────

@router.post(
    "/conversations/{conversation_id}/messages",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
)
async def send_message(
    conversation_id: UUID,
    body: MessageCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(security.get_current_user),
) -> Any:
    """
    Send a message in a conversation.
    The message is automatically translated and analyzed by AI.
    """
    # Verify conversation ownership
    result = await db.execute(
        select(Conversation)
        .filter(Conversation.id == conversation_id, Conversation.user_id == current_user.id)
    )
    conversation = result.scalars().first()
    if not conversation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    # 1. Translate
    translated_text = await translate_text(
        text=body.text,
        target_language=body.target_language,
        source_language=body.source_language,
    )

    # 2. AI Analysis
    analysis = await analyze_message_with_ai(
        original_text=body.text,
        translated_text=translated_text,
        target_language=body.target_language,
    )

    # 3. Persist message
    new_message = Message(
        conversation_id=conversation_id,
        sender="user",
        source_lang=body.source_language,
        target_lang=body.target_language,
        original_text=body.text,
        translated_text=translated_text,
        summary=analysis.get("summary"),
        intent=analysis.get("intent"),
        tone=analysis.get("tone"),
        action_items=analysis.get("action_items", []),
        suggested_replies=analysis.get("suggested_replies", []),
    )
    db.add(new_message)

    # Update conversation metadata
    conversation.message_count += 1
    if not conversation.source_lang and body.source_language:
        conversation.source_lang = body.source_language
    if not conversation.target_lang:
        conversation.target_lang = body.target_language

    await db.commit()
    await db.refresh(new_message)

    logger.info(f"Message sent in conversation {conversation_id}")
    return new_message


@router.get("/conversations/{conversation_id}/messages", response_model=list[MessageResponse])
async def list_messages(
    conversation_id: UUID,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(security.get_current_user),
) -> Any:
    """List messages in a conversation with pagination."""
    # Verify ownership
    result = await db.execute(
        select(Conversation)
        .filter(Conversation.id == conversation_id, Conversation.user_id == current_user.id)
    )
    if not result.scalars().first():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    messages_result = await db.execute(
        select(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.created_at)
        .offset(skip)
        .limit(limit)
    )
    return messages_result.scalars().all()
