"""Pydantic schemas for Conversation and Message models."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


# ── Message Schemas ──────────────────────────────────────────────

class MessageCreate(BaseModel):
    text: str = Field(..., min_length=1, max_length=10000)
    target_language: str = Field(..., min_length=2, max_length=10)
    source_language: Optional[str] = Field(None, min_length=2, max_length=10)


class MessageResponse(BaseModel):
    id: UUID
    conversation_id: UUID
    sender: str
    source_lang: Optional[str] = None
    target_lang: Optional[str] = None
    original_text: str
    translated_text: Optional[str] = None
    summary: Optional[str] = None
    intent: Optional[str] = None
    tone: Optional[str] = None
    action_items: list[str] = []
    suggested_replies: list[str] = []
    created_at: datetime

    model_config = {"from_attributes": True}


# ── Conversation Schemas ─────────────────────────────────────────

class ConversationCreate(BaseModel):
    title: Optional[str] = "New Conversation"
    source_lang: Optional[str] = None
    target_lang: Optional[str] = None


class ConversationUpdate(BaseModel):
    title: Optional[str] = None
    is_archived: Optional[bool] = None


class ConversationResponse(BaseModel):
    id: UUID
    title: Optional[str] = None
    source_lang: Optional[str] = None
    target_lang: Optional[str] = None
    is_archived: bool = False
    message_count: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ConversationWithMessages(ConversationResponse):
    messages: list[MessageResponse] = []
