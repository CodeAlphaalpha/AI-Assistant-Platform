"""Pydantic schemas for Document model."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel


class DocumentResponse(BaseModel):
    id: UUID
    file_name: str
    file_type: str
    file_size_bytes: Optional[int] = None
    status: str
    source_lang: Optional[str] = None
    target_lang: Optional[str] = None
    summary: Optional[str] = None
    key_points: list[str] = []
    action_items: list[str] = []
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DocumentListResponse(BaseModel):
    id: UUID
    file_name: str
    file_type: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}
