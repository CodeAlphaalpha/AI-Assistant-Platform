"""Translation and AI analysis service for LinguaAI."""

from app.services.ai.translation_service import translation_service, SUPPORTED_LANGUAGES
from app.services.ai.gemini_service import gemini_service
from app.core.logging import get_logger

logger = get_logger("translation_service")

# Re-export for backwards compatibility
async def translate_text(text: str, target_language: str, source_language: str = None) -> str:
    """Translate text using the translation service."""
    return await translation_service.translate(text, target_language, source_language)


async def analyze_message_with_ai(
    original_text: str,
    translated_text: str,
    target_language: str = "en",
) -> dict:
    """Analyze message using Gemini AI service."""
    return await gemini_service.analyze_message(
        original_text=original_text,
        translated_text=translated_text,
        target_language=target_language,
    )


def validate_language(code: str) -> bool:
    """Validate language code."""
    return translation_service.validate_language(code)


def get_language_name(code: str) -> str:
    """Get language name from code."""
    return translation_service.get_language_name(code)
