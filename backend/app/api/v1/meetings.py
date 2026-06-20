"""Meeting API router — upload audio, process transcripts, and generate summaries."""

import os
import uuid as uuid_mod
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import desc

from app.core import security
from app.core.config import settings
from app.core.logging import get_logger
from app.db.database import get_db
from app.db.models import User, Meeting
from app.schemas.meeting import MeetingResponse, MeetingListResponse

logger = get_logger("meetings")
router = APIRouter()

ALLOWED_AUDIO_TYPES = {"audio/mpeg", "audio/wav", "audio/ogg", "audio/webm", "video/mp4", "video/webm"}


@router.get("/", response_model=list[MeetingListResponse])
async def list_meetings(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(security.get_current_user),
) -> Any:
    """List all meetings for the current user."""
    result = await db.execute(
        select(Meeting)
        .filter(Meeting.user_id == current_user.id)
        .order_by(desc(Meeting.created_at))
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


@router.get("/{meeting_id}", response_model=MeetingResponse)
async def get_meeting(
    meeting_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(security.get_current_user),
) -> Any:
    """Get full meeting details including transcript, summary, and action items."""
    result = await db.execute(
        select(Meeting).filter(Meeting.id == meeting_id, Meeting.user_id == current_user.id)
    )
    meeting = result.scalars().first()
    if not meeting:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meeting not found")
    return meeting


@router.post("/upload", response_model=MeetingResponse, status_code=status.HTTP_201_CREATED)
async def upload_meeting(
    title: str = Form(default="Untitled Meeting"),
    source_lang: str = Form(default=None),
    target_lang: str = Form(default=None),
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(security.get_current_user),
) -> Any:
    """
    Upload an audio/video file for meeting transcription and analysis.
    The file is saved and a meeting record is created with 'pending' status.
    Processing will be handled asynchronously by the Celery worker.
    """
    if file.content_type not in ALLOWED_AUDIO_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported file type: {file.content_type}. Allowed: {', '.join(ALLOWED_AUDIO_TYPES)}",
        )

    # Check file size
    file_content = await file.read()
    file_size_mb = len(file_content) / (1024 * 1024)
    if file_size_mb > settings.MAX_UPLOAD_SIZE_MB:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large ({file_size_mb:.1f} MB). Max: {settings.MAX_UPLOAD_SIZE_MB} MB",
        )

    # Save file
    upload_dir = os.path.join(settings.UPLOAD_DIR, "meetings")
    os.makedirs(upload_dir, exist_ok=True)
    file_ext = os.path.splitext(file.filename or "audio.wav")[1]
    file_name = f"{uuid_mod.uuid4()}{file_ext}"
    file_path = os.path.join(upload_dir, file_name)

    with open(file_path, "wb") as f:
        f.write(file_content)

    logger.info(f"Meeting file saved: {file_path} ({file_size_mb:.1f} MB)")

    # Create meeting record
    meeting = Meeting(
        user_id=current_user.id,
        title=title,
        status="pending",
        audio_file_url=file_path,
        source_lang=source_lang,
        target_lang=target_lang,
    )
    db.add(meeting)
    await db.commit()
    await db.refresh(meeting)

    # TODO: Dispatch Celery task for async transcription
    # from app.worker.tasks import process_meeting
    # process_meeting.delay(str(meeting.id))

    logger.info(f"Meeting created: {meeting.id}")
    return meeting


@router.delete("/{meeting_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_meeting(
    meeting_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(security.get_current_user),
) -> None:
    """Delete a meeting record and its associated audio file."""
    result = await db.execute(
        select(Meeting).filter(Meeting.id == meeting_id, Meeting.user_id == current_user.id)
    )
    meeting = result.scalars().first()
    if not meeting:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Meeting not found")

    # Clean up file
    if meeting.audio_file_url and os.path.exists(meeting.audio_file_url):
        os.remove(meeting.audio_file_url)
        logger.info(f"Deleted audio file: {meeting.audio_file_url}")

    await db.delete(meeting)
    await db.commit()
    logger.info(f"Meeting deleted: {meeting_id}")
