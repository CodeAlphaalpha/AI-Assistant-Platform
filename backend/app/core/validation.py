"""Input validation utilities and middleware."""

import re
from typing import Any, Optional
from fastapi import HTTPException, status
from pydantic import BaseModel, Field, field_validator

from app.core.logging import get_logger

logger = get_logger("validation")


class ValidationError(HTTPException):
    """Custom validation error."""
    
    def __init__(self, field: str, message: str):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"field": field, "message": message},
        )


# ── Validators ───────────────────────────────────────────────────

def validate_email(email: str) -> bool:
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_password(password: str) -> tuple[bool, Optional[str]]:
    """
    Validate password strength.
    
    Requirements:
    - At least 8 characters
    - Contains uppercase letter
    - Contains lowercase letter
    - Contains number
    - Contains special character
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    
    if not re.search(r'\d', password):
        return False, "Password must contain at least one number"
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False, "Password must contain at least one special character"
    
    return True, None


def validate_language_code(code: str) -> bool:
    """Validate language code format (2-10 chars, lowercase)."""
    return bool(re.match(r'^[a-z]{2,10}$', code))


def validate_uuid(uuid_str: str) -> bool:
    """Validate UUID format."""
    pattern = r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
    return bool(re.match(pattern, uuid_str.lower()))


def sanitize_html(text: str) -> str:
    """Remove HTML tags from text to prevent XSS."""
    return re.sub(r'<[^>]+>', '', text)


def validate_filename(filename: str) -> bool:
    """Validate filename (no path traversal, no special chars)."""
    # Block path traversal attempts
    if '..' in filename or '/' in filename or '\\' in filename:
        return False
    
    # Allow alphanumeric, dots, dashes, underscores
    pattern = r'^[a-zA-Z0-9._-]+$'
    return bool(re.match(pattern, filename))


def validate_text_length(text: str, min_len: int = 1, max_len: int = 10000) -> tuple[bool, Optional[str]]:
    """Validate text length."""
    length = len(text)
    
    if length < min_len:
        return False, f"Text must be at least {min_len} characters"
    
    if length > max_len:
        return False, f"Text must not exceed {max_len} characters"
    
    return True, None


def validate_url(url: str) -> bool:
    """Validate URL format."""
    pattern = r'^https?://[^\s/$.?#].[^\s]*$'
    return bool(re.match(pattern, url))


# ── Pydantic Validators ──────────────────────────────────────────

class ValidatedEmail(BaseModel):
    """Email validation model."""
    email: str
    
    @field_validator('email')
    @classmethod
    def validate_email_format(cls, v: str) -> str:
        if not validate_email(v):
            raise ValueError("Invalid email format")
        return v.lower()


class ValidatedPassword(BaseModel):
    """Password validation model."""
    password: str
    
    @field_validator('password')
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        valid, message = validate_password(v)
        if not valid:
            raise ValueError(message)
        return v


class ValidatedText(BaseModel):
    """Text validation model with length constraints."""
    text: str = Field(..., min_length=1, max_length=10000)
    
    @field_validator('text')
    @classmethod
    def sanitize_text(cls, v: str) -> str:
        # Remove HTML tags
        return sanitize_html(v)


class ValidatedLanguageCode(BaseModel):
    """Language code validation model."""
    language: str
    
    @field_validator('language')
    @classmethod
    def validate_language(cls, v: str) -> str:
        if not validate_language_code(v):
            raise ValueError("Invalid language code format")
        return v.lower()


# ── Input Sanitization ───────────────────────────────────────────

def sanitize_input(data: Any) -> Any:
    """
    Recursively sanitize input data to prevent injection attacks.
    
    - Removes HTML tags from strings
    - Validates nested structures
    """
    if isinstance(data, str):
        return sanitize_html(data)
    
    elif isinstance(data, dict):
        return {key: sanitize_input(value) for key, value in data.items()}
    
    elif isinstance(data, list):
        return [sanitize_input(item) for item in data]
    
    else:
        return data


# ── SQL Injection Prevention ─────────────────────────────────────

def detect_sql_injection(text: str) -> bool:
    """
    Detect potential SQL injection patterns.
    
    Note: This is a defense-in-depth measure. Primary protection
    comes from using parameterized queries with SQLAlchemy.
    """
    sql_patterns = [
        r"('\s*(OR|AND)\s*'?\d)",
        r"('\s*(OR|AND)\s*'?')",
        r"(;\s*(DROP|DELETE|INSERT|UPDATE|CREATE|ALTER))",
        r"(UNION\s+SELECT)",
        r"(--\s*$)",
        r"(/\*.*\*/)",
    ]
    
    for pattern in sql_patterns:
        if re.search(pattern, text, re.IGNORECASE):
            logger.warning(f"Potential SQL injection detected: {pattern}")
            return True
    
    return False


def validate_no_sql_injection(text: str):
    """Raise error if SQL injection detected."""
    if detect_sql_injection(text):
        raise ValidationError("text", "Invalid input detected")
