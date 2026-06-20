"""Enhanced translation service with Google Translate API."""

import asyncio
from typing import Optional
import httpx

from app.core.config import settings
from app.core.logging import get_logger
from app.core.exceptions import TranslationError
from app.core.cache import cached

logger = get_logger("translation_service")

# Comprehensive language support
SUPPORTED_LANGUAGES = {
    "af": "Afrikaans", "sq": "Albanian", "am": "Amharic", "ar": "Arabic",
    "hy": "Armenian", "az": "Azerbaijani", "eu": "Basque", "be": "Belarusian",
    "bn": "Bengali", "bs": "Bosnian", "bg": "Bulgarian", "ca": "Catalan",
    "ceb": "Cebuano", "zh": "Chinese", "co": "Corsican", "hr": "Croatian",
    "cs": "Czech", "da": "Danish", "nl": "Dutch", "en": "English",
    "eo": "Esperanto", "et": "Estonian", "fi": "Finnish", "fr": "French",
    "fy": "Frisian", "gl": "Galician", "ka": "Georgian", "de": "German",
    "el": "Greek", "gu": "Gujarati", "ht": "Haitian Creole", "ha": "Hausa",
    "haw": "Hawaiian", "he": "Hebrew", "hi": "Hindi", "hmn": "Hmong",
    "hu": "Hungarian", "is": "Icelandic", "ig": "Igbo", "id": "Indonesian",
    "ga": "Irish", "it": "Italian", "ja": "Japanese", "jv": "Javanese",
    "kn": "Kannada", "kk": "Kazakh", "km": "Khmer", "rw": "Kinyarwanda",
    "ko": "Korean", "ku": "Kurdish", "ky": "Kyrgyz", "lo": "Lao",
    "la": "Latin", "lv": "Latvian", "lt": "Lithuanian", "lb": "Luxembourgish",
    "mk": "Macedonian", "mg": "Malagasy", "ms": "Malay", "ml": "Malayalam",
    "mt": "Maltese", "mi": "Maori", "mr": "Marathi", "mn": "Mongolian",
    "my": "Myanmar (Burmese)", "ne": "Nepali", "no": "Norwegian", "ny": "Nyanja (Chichewa)",
    "or": "Odia (Oriya)", "ps": "Pashto", "fa": "Persian", "pl": "Polish",
    "pt": "Portuguese", "pa": "Punjabi", "ro": "Romanian", "ru": "Russian",
    "sm": "Samoan", "gd": "Scots Gaelic", "sr": "Serbian", "st": "Sesotho",
    "sn": "Shona", "sd": "Sindhi", "si": "Sinhala (Sinhalese)", "sk": "Slovak",
    "sl": "Slovenian", "so": "Somali", "es": "Spanish", "su": "Sundanese",
    "sw": "Swahili", "sv": "Swedish", "tl": "Tagalog (Filipino)", "tg": "Tajik",
    "ta": "Tamil", "tt": "Tatar", "te": "Telugu", "th": "Thai",
    "tr": "Turkish", "tk": "Turkmen", "uk": "Ukrainian", "ur": "Urdu",
    "ug": "Uyghur", "uz": "Uzbek", "vi": "Vietnamese", "cy": "Welsh",
    "xh": "Xhosa", "yi": "Yiddish", "yo": "Yoruba", "zu": "Zulu"
}


class TranslationService:
    """Service for text translation using Google Translate API."""

    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY  # Google Cloud API key
        self.base_url = "https://translation.googleapis.com/language/translate/v2"
        self.timeout = settings.TRANSLATION_TIMEOUT

    @cached(expire=3600, prefix="translate")
    async def translate(
        self,
        text: str,
        target_language: str,
        source_language: Optional[str] = None,
    ) -> str:
        """
        Translate text to target language.
        
        Args:
            text: Text to translate
            target_language: Target language code (e.g., 'es', 'fr')
            source_language: Source language code (optional, auto-detect if None)
        
        Returns:
            Translated text
        """
        logger.info(f"Translating {len(text)} chars to {target_language}")

        # Mock response for development
        if settings.MOCK_AI_SERVICES:
            await asyncio.sleep(0.3)
            target_name = SUPPORTED_LANGUAGES.get(target_language, target_language)
            return f"[{target_name} Translation]: {text}"

        if not self.api_key:
            raise TranslationError("Google Translate API key not configured")

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                params = {
                    "key": self.api_key,
                    "q": text,
                    "target": target_language,
                }
                if source_language:
                    params["source"] = source_language

                response = await client.post(self.base_url, params=params)
                response.raise_for_status()
                
                result = response.json()
                translated = result["data"]["translations"][0]["translatedText"]
                
                logger.info("Translation completed successfully")
                return translated

        except httpx.HTTPStatusError as e:
            logger.error(f"Translation API error: {e}")
            raise TranslationError(f"Translation failed: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Translation failed: {e}")
            raise TranslationError(f"Translation error: {str(e)}")

    async def detect_language(self, text: str) -> str:
        """
        Detect the language of text.
        
        Returns:
            Language code (e.g., 'en', 'es')
        """
        if settings.MOCK_AI_SERVICES:
            return "en"

        if not self.api_key:
            raise TranslationError("API key not configured")

        url = f"https://translation.googleapis.com/language/translate/v2/detect"
        
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                params = {"key": self.api_key, "q": text}
                response = await client.post(url, params=params)
                response.raise_for_status()
                
                result = response.json()
                detected = result["data"]["detections"][0][0]["language"]
                logger.info(f"Detected language: {detected}")
                return detected

        except Exception as e:
            logger.error(f"Language detection failed: {e}")
            return "en"  # Default to English

    def get_language_name(self, code: str) -> str:
        """Get language name from code."""
        return SUPPORTED_LANGUAGES.get(code, code)

    def validate_language(self, code: str) -> bool:
        """Check if language code is supported."""
        return code in SUPPORTED_LANGUAGES

    def get_supported_languages(self) -> dict:
        """Get all supported languages."""
        return SUPPORTED_LANGUAGES.copy()


# Singleton instance
translation_service = TranslationService()
