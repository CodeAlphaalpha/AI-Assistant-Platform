"""Google Text-to-Speech service for voice synthesis."""

import asyncio
import os
import uuid
from typing import Optional
from google.cloud import texttospeech_v1 as texttospeech

from app.core.config import settings
from app.core.logging import get_logger
from app.core.exceptions import AIAnalysisError

logger = get_logger("tts_service")


class TextToSpeechService:
    """Service for converting text to speech using Google Cloud Text-to-Speech."""

    def __init__(self):
        self.timeout = settings.TTS_TIMEOUT
        self.output_dir = os.path.join(settings.UPLOAD_DIR, "audio")
        os.makedirs(self.output_dir, exist_ok=True)

    async def synthesize_speech(
        self,
        text: str,
        language_code: str = "en-US",
        voice_gender: str = "NEUTRAL",
        speaking_rate: float = 1.0,
    ) -> str:
        """
        Convert text to speech and save as audio file.
        
        Args:
            text: Text to convert to speech
            language_code: Language code (e.g., 'en-US', 'es-ES')
            voice_gender: MALE, FEMALE, or NEUTRAL
            speaking_rate: Speed of speech (0.25 to 4.0, default 1.0)
        
        Returns:
            Path to generated audio file
        """
        logger.info(f"Synthesizing speech: {len(text)} chars, lang: {language_code}")

        if settings.MOCK_AI_SERVICES:
            await asyncio.sleep(1)
            return self._mock_synthesize(text, language_code)

        try:
            # Initialize client
            client = texttospeech.TextToSpeechClient()

            # Set input text
            synthesis_input = texttospeech.SynthesisInput(text=text)

            # Select voice parameters
            voice = texttospeech.VoiceSelectionParams(
                language_code=language_code,
                ssml_gender=self._get_gender_enum(voice_gender),
            )

            # Select audio config
            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3,
                speaking_rate=speaking_rate,
                pitch=0.0,
            )

            # Perform text-to-speech
            logger.info("Sending request to Google Text-to-Speech API...")
            response = client.synthesize_speech(
                input=synthesis_input,
                voice=voice,
                audio_config=audio_config,
            )

            # Save audio file
            filename = f"tts_{uuid.uuid4()}.mp3"
            file_path = os.path.join(self.output_dir, filename)

            with open(file_path, "wb") as out:
                out.write(response.audio_content)

            logger.info(f"Audio saved: {file_path} ({len(response.audio_content)} bytes)")
            return file_path

        except Exception as e:
            logger.error(f"Text-to-speech failed: {e}")
            raise AIAnalysisError(f"Speech synthesis failed: {str(e)}")

    async def synthesize_with_ssml(
        self,
        ssml_text: str,
        language_code: str = "en-US",
        voice_gender: str = "NEUTRAL",
    ) -> str:
        """
        Convert SSML-formatted text to speech for advanced control.
        
        SSML allows control over pronunciation, pitch, rate, volume, etc.
        Example:
            <speak>
                Hello! <break time="1s"/>
                This is <emphasis>important</emphasis>.
            </speak>
        """
        logger.info(f"Synthesizing SSML speech: {len(ssml_text)} chars")

        if settings.MOCK_AI_SERVICES:
            await asyncio.sleep(1)
            return self._mock_synthesize(ssml_text, language_code, ssml=True)

        try:
            client = texttospeech.TextToSpeechClient()

            synthesis_input = texttospeech.SynthesisInput(ssml=ssml_text)

            voice = texttospeech.VoiceSelectionParams(
                language_code=language_code,
                ssml_gender=self._get_gender_enum(voice_gender),
            )

            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3,
            )

            response = client.synthesize_speech(
                input=synthesis_input,
                voice=voice,
                audio_config=audio_config,
            )

            filename = f"tts_ssml_{uuid.uuid4()}.mp3"
            file_path = os.path.join(self.output_dir, filename)

            with open(file_path, "wb") as out:
                out.write(response.audio_content)

            logger.info(f"SSML audio saved: {file_path}")
            return file_path

        except Exception as e:
            logger.error(f"SSML text-to-speech failed: {e}")
            raise AIAnalysisError(f"SSML speech synthesis failed: {str(e)}")

    def _get_gender_enum(self, gender: str):
        """Convert string gender to enum."""
        gender_map = {
            "MALE": texttospeech.SsmlVoiceGender.MALE,
            "FEMALE": texttospeech.SsmlVoiceGender.FEMALE,
            "NEUTRAL": texttospeech.SsmlVoiceGender.NEUTRAL,
        }
        return gender_map.get(gender.upper(), texttospeech.SsmlVoiceGender.NEUTRAL)

    def _mock_synthesize(self, text: str, language_code: str, ssml: bool = False) -> str:
        """Generate mock audio file for development."""
        filename = f"tts_mock_{uuid.uuid4()}.mp3"
        file_path = os.path.join(self.output_dir, filename)

        # Create a tiny empty MP3 file
        with open(file_path, "wb") as f:
            # Minimal valid MP3 header
            f.write(b'\xff\xfb\x90\x00' + b'\x00' * 100)

        logger.info(f"Mock audio created: {file_path}")
        return file_path


# Singleton instance
tts_service = TextToSpeechService()
