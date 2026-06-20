from pydantic_settings import BaseSettings
from typing import Optional
from pydantic import field_validator, ValidationError
import os


class Settings(BaseSettings):
    # ── App ──────────────────────────────────────────────────────
    PROJECT_NAME: str = "LinguaAI"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"  # development | staging | production

    # ── Security ─────────────────────────────────────────────────
    SECRET_KEY: str = "change-me-in-production-linguaai-2026"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30
    
    # ── Rate Limiting ────────────────────────────────────────────
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_PER_MINUTE: int = 100
    
    # ── Database ─────────────────────────────────────────────────
    DATABASE_URL: str = "postgresql+asyncpg://linguaai:linguaai_password@localhost:5432/linguaai_db"
    DB_POOL_SIZE: int = 10
    DB_MAX_OVERFLOW: int = 20

    # ── Redis ────────────────────────────────────────────────────
    REDIS_URL: str = "redis://localhost:6379/0"
    CACHE_DEFAULT_TTL: int = 300  # 5 minutes
    
    # ── CORS ─────────────────────────────────────────────────────
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:8000"]

    # ── AI Services ──────────────────────────────────────────────
    MOCK_AI_SERVICES: bool = True
    OPENAI_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None
    GOOGLE_APPLICATION_CREDENTIALS: Optional[str] = None
    GOOGLE_CLOUD_PROJECT_ID: Optional[str] = None
    
    # AI Service Timeouts (seconds)
    AI_REQUEST_TIMEOUT: int = 30
    TRANSLATION_TIMEOUT: int = 15
    TTS_TIMEOUT: int = 20
    STT_TIMEOUT: int = 60

    # ── File Storage ─────────────────────────────────────────────
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE_MB: int = 50
    MAX_AUDIO_SIZE_MB: int = 100
    MAX_DOCUMENT_SIZE_MB: int = 50
    MAX_IMAGE_SIZE_MB: int = 10
    
    # ── Celery ───────────────────────────────────────────────────
    CELERY_BROKER_URL: Optional[str] = None
    CELERY_RESULT_BACKEND: Optional[str] = None
    
    # ── Logging ──────────────────────────────────────────────────
    LOG_LEVEL: str = "INFO"
    LOG_FILE: Optional[str] = None
    
    # ── Sentry (Error Tracking) ──────────────────────────────────
    SENTRY_DSN: Optional[str] = None
    SENTRY_ENVIRONMENT: Optional[str] = None
    SENTRY_TRACES_SAMPLE_RATE: float = 0.1

    @field_validator('SECRET_KEY')
    @classmethod
    def validate_secret_key(cls, v: str, info) -> str:
        """Ensure secret key is secure in production."""
        env = info.data.get('ENVIRONMENT', 'development')
        if env == 'production' and v == "change-me-in-production-linguaai-2026":
            raise ValueError("SECRET_KEY must be changed in production!")
        return v

    @field_validator('CELERY_BROKER_URL', mode='before')
    @classmethod
    def set_celery_broker(cls, v: Optional[str], info) -> str:
        """Default Celery broker to Redis URL if not set."""
        if v is None:
            return info.data.get('REDIS_URL', 'redis://localhost:6379/0')
        return v

    @field_validator('CELERY_RESULT_BACKEND', mode='before')
    @classmethod
    def set_celery_backend(cls, v: Optional[str], info) -> str:
        """Default Celery result backend to Redis URL if not set."""
        if v is None:
            return info.data.get('REDIS_URL', 'redis://localhost:6379/0')
        return v

    @property
    def is_production(self) -> bool:
        """Check if running in production."""
        return self.ENVIRONMENT == "production"

    @property
    def is_development(self) -> bool:
        """Check if running in development."""
        return self.ENVIRONMENT == "development"

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": False,
    }


settings = Settings()
