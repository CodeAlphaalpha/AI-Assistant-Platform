"""File upload validation and utilities."""

import os
import mimetypes
from typing import Optional, Tuple
from pathlib import Path

from fastapi import UploadFile, HTTPException, status
from app.core.logging import get_logger

logger = get_logger("file_validation")

# File type configurations
ALLOWED_AUDIO_TYPES = {
    "audio/mpeg", "audio/mp3", "audio/wav", "audio/ogg",
    "audio/webm", "audio/m4a", "video/mp4", "video/webm"
}

ALLOWED_DOCUMENT_TYPES = {
    "application/pdf",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "text/plain",
}

ALLOWED_IMAGE_TYPES = {
    "image/png", "image/jpeg", "image/jpg",
    "image/webp", "image/gif", "image/bmp"
}

# File size limits (in bytes)
MAX_AUDIO_SIZE = 100 * 1024 * 1024  # 100 MB
MAX_DOCUMENT_SIZE = 50 * 1024 * 1024  # 50 MB
MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10 MB


class FileValidationError(HTTPException):
    """File validation error."""
    
    def __init__(self, message: str):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=message,
        )


def get_file_extension(filename: str) -> str:
    """Extract file extension from filename."""
    return Path(filename).suffix.lower()


def validate_file_extension(filename: str, allowed_extensions: set) -> bool:
    """Check if file extension is allowed."""
    ext = get_file_extension(filename)
    return ext in allowed_extensions


def get_mime_type(filename: str) -> Optional[str]:
    """Get MIME type from filename."""
    mime_type, _ = mimetypes.guess_type(filename)
    return mime_type


async def validate_upload_file(
    file: UploadFile,
    allowed_types: set,
    max_size: int,
    file_category: str = "file"
) -> Tuple[bytes, str]:
    """
    Validate uploaded file.
    
    Args:
        file: FastAPI UploadFile object
        allowed_types: Set of allowed MIME types
        max_size: Maximum file size in bytes
        file_category: Category name for error messages
    
    Returns:
        Tuple of (file_content, content_type)
    
    Raises:
        FileValidationError: If validation fails
    """
    # Check MIME type
    if file.content_type not in allowed_types:
        allowed_str = ", ".join(sorted(allowed_types))
        raise FileValidationError(
            f"Invalid {file_category} type: {file.content_type}. "
            f"Allowed types: {allowed_str}"
        )
    
    # Read file content
    content = await file.read()
    file_size = len(content)
    
    # Check file size
    if file_size > max_size:
        size_mb = file_size / (1024 * 1024)
        max_mb = max_size / (1024 * 1024)
        raise FileValidationError(
            f"{file_category.capitalize()} too large: {size_mb:.1f} MB. "
            f"Maximum allowed: {max_mb:.1f} MB"
        )
    
    # Check if file is empty
    if file_size == 0:
        raise FileValidationError(f"{file_category.capitalize()} is empty")
    
    logger.info(
        f"File validated: {file.filename} "
        f"({file_size / 1024:.1f} KB, {file.content_type})"
    )
    
    return content, file.content_type


async def validate_audio_file(file: UploadFile) -> Tuple[bytes, str]:
    """Validate audio file upload."""
    return await validate_upload_file(
        file, ALLOWED_AUDIO_TYPES, MAX_AUDIO_SIZE, "audio"
    )


async def validate_document_file(file: UploadFile) -> Tuple[bytes, str]:
    """Validate document file upload."""
    return await validate_upload_file(
        file, ALLOWED_DOCUMENT_TYPES, MAX_DOCUMENT_SIZE, "document"
    )


async def validate_image_file(file: UploadFile) -> Tuple[bytes, str]:
    """Validate image file upload."""
    return await validate_upload_file(
        file, ALLOWED_IMAGE_TYPES, MAX_IMAGE_SIZE, "image"
    )


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to prevent path traversal and other attacks.
    
    - Removes path components
    - Replaces dangerous characters
    - Limits length
    """
    # Get base filename (no path)
    base = os.path.basename(filename)
    
    # Remove or replace dangerous characters
    safe = base.replace("..", "").replace("/", "").replace("\\", "")
    
    # Limit length
    if len(safe) > 255:
        name, ext = os.path.splitext(safe)
        safe = name[:250] + ext
    
    return safe or "file.bin"


def get_unique_filename(base_filename: str, uuid_str: str) -> str:
    """Generate unique filename using UUID."""
    ext = get_file_extension(base_filename)
    return f"{uuid_str}{ext}"


def get_file_category(mime_type: str) -> str:
    """Determine file category from MIME type."""
    if mime_type in ALLOWED_AUDIO_TYPES:
        return "audio"
    elif mime_type in ALLOWED_DOCUMENT_TYPES:
        return "document"
    elif mime_type in ALLOWED_IMAGE_TYPES:
        return "image"
    else:
        return "unknown"


def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable form."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"
