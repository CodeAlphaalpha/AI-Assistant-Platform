"""Document & OCR API router — upload, translate, and analyze documents and images."""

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
from app.db.models import User, Document
from app.schemas.document import DocumentResponse, DocumentListResponse

logger = get_logger("documents")
router = APIRouter()

ALLOWED_DOC_TYPES = {
    "application/pdf", "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "text/plain",
}
ALLOWED_IMAGE_TYPES = {"image/png", "image/jpeg", "image/webp", "image/gif"}


@router.get("/", response_model=list[DocumentListResponse])
async def list_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(security.get_current_user),
) -> Any:
    """List all documents for the current user."""
    result = await db.execute(
        select(Document)
        .filter(Document.user_id == current_user.id)
        .order_by(desc(Document.created_at))
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(security.get_current_user),
) -> Any:
    """Get full document details."""
    result = await db.execute(
        select(Document).filter(Document.id == document_id, Document.user_id == current_user.id)
    )
    document = result.scalars().first()
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    return document


@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(
    target_lang: str = Form(default="en"),
    source_lang: str = Form(default=None),
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(security.get_current_user),
) -> Any:
    """Upload a document (PDF, DOCX, TXT) for translation and analysis."""
    allowed = ALLOWED_DOC_TYPES | ALLOWED_IMAGE_TYPES
    if file.content_type not in allowed:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported file type: {file.content_type}",
        )

    file_content = await file.read()
    file_size = len(file_content)
    file_size_mb = file_size / (1024 * 1024)

    if file_size_mb > settings.MAX_UPLOAD_SIZE_MB:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large ({file_size_mb:.1f} MB). Max: {settings.MAX_UPLOAD_SIZE_MB} MB",
        )

    # Determine file type category
    is_image = file.content_type in ALLOWED_IMAGE_TYPES
    file_type = "image" if is_image else file.content_type.split("/")[-1]

    # Save file
    upload_dir = os.path.join(settings.UPLOAD_DIR, "documents")
    os.makedirs(upload_dir, exist_ok=True)
    file_ext = os.path.splitext(file.filename or "file.bin")[1]
    saved_name = f"{uuid_mod.uuid4()}{file_ext}"
    file_path = os.path.join(upload_dir, saved_name)

    with open(file_path, "wb") as f:
        f.write(file_content)

    logger.info(f"Document saved: {file_path} ({file_size_mb:.1f} MB, type={file_type})")

    document = Document(
        user_id=current_user.id,
        file_name=file.filename or saved_name,
        file_url=file_path,
        file_type=file_type,
        file_size_bytes=file_size,
        status="pending",
        source_lang=source_lang,
        target_lang=target_lang,
    )
    db.add(document)
    await db.commit()
    await db.refresh(document)

    # TODO: Dispatch Celery task for async processing
    # from app.worker.tasks import process_document
    # process_document.delay(str(document.id))

    logger.info(f"Document created: {document.id}")
    return document


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(security.get_current_user),
) -> None:
    """Delete a document and its associated files."""
    result = await db.execute(
        select(Document).filter(Document.id == document_id, Document.user_id == current_user.id)
    )
    document = result.scalars().first()
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    for path in [document.file_url, document.translated_file_url]:
        if path and os.path.exists(path):
            os.remove(path)

    await db.delete(document)
    await db.commit()
    logger.info(f"Document deleted: {document_id}")
