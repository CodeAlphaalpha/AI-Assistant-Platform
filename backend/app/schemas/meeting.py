"""Pydantic schemas for Meeting model."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class MeetingCreate(BaseModel):
    title: str = Field(default="Untitled Meeting", max_length=255)
    source_lang: Optional[str] = None
    target_lang: Optional[str] = None


class MeetingResponse(BaseModel):
    id: UUID
    title: str
    status: str
    audio_file_url: Optional[str] = None
    duration_seconds: Optional[int] = None
    source_lang: Optional[str] = None
    target_lang: Optional[str] = None
    transcript: Optional[str] = None
    translated_transcript: Optional[str] = None
    summary: Optional[str] = None
    action_items: list[str] = []
    key_decisions: list[str] = []
    follow_up_email: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class MeetingListResponse(BaseModel):
    id: UUID
    title: str
    status: str
    duration_seconds: Optional[int] = None
    created_at: datetime

    model_config = {"from_attributes": True}
