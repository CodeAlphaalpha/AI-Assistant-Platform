"""Global exception handlers for the FastAPI application."""

import traceback
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from app.core.logging import get_logger

logger = get_logger("exceptions")


class LinguaAIException(Exception):
    """Base exception for all LinguaAI application errors."""

    def __init__(self, message: str, status_code: int = 500, detail: str | None = None):
        self.message = message
        self.status_code = status_code
        self.detail = detail
        super().__init__(self.message)


class TranslationError(LinguaAIException):
    """Raised when a translation operation fails."""

    def __init__(self, message: str = "Translation service unavailable"):
        super().__init__(message, status_code=502)


class AIAnalysisError(LinguaAIException):
    """Raised when AI analysis fails."""

    def __init__(self, message: str = "AI analysis service unavailable"):
        super().__init__(message, status_code=502)


class FileProcessingError(LinguaAIException):
    """Raised when file processing fails."""

    def __init__(self, message: str = "Failed to process uploaded file"):
        super().__init__(message, status_code=422)


def register_exception_handlers(app: FastAPI) -> None:
    """Register global exception handlers on the app."""

    @app.exception_handler(LinguaAIException)
    async def linguaai_exception_handler(request: Request, exc: LinguaAIException):
        logger.error(f"LinguaAIException: {exc.message} | path={request.url.path}")
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": True,
                "message": exc.message,
                "detail": exc.detail,
            },
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.critical(
            f"Unhandled exception: {type(exc).__name__}: {exc} | path={request.url.path}\n"
            f"{traceback.format_exc()}"
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": True,
                "message": "An unexpected internal error occurred.",
            },
        )
