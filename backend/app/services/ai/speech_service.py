"""Google Speech-to-Text service for audio transcription."""

import asyncio
import os
from typing import Optional
from google.cloud import speech_v1 as speech

from app.core.config import settings
from app.core.logging import get_logger
from app.core.exceptions import AIAnalysisError

logger = get_logger("speech_service")


class SpeechToTextService:
    """Service for converting speech to text using Google Cloud Speech-to-Text."""

    def __init__(self):
        self.timeout = settings.STT_TIMEOUT
        
    async def transcribe_audio(
        self,
        audio_file_path: str,
        language_code: str = "en-US",
        enable_automatic_punctuation: bool = True,
    ) -> dict:
        """
        Transcribe audio file to text.
        
        Args:
            audio_file_path: Path to audio file
            language_code: Language code (e.g., 'en-US', 'es-ES')
            enable_automatic_punctuation: Add punctuation automatically
        
        Returns:
            Dict with transcript, confidence, and word timings
        """
        logger.info(f"Transcribing audio: {audio_file_path} (lang: {language_code})")

        if settings.MOCK_AI_SERVICES:
            await asyncio.sleep(2)  # Simulate processing time
            return await self._mock_transcribe(audio_file_path)

        try:
            # Read audio file
            with open(audio_file_path, "rb") as audio_file:
                content = audio_file.read()

            # Initialize client
            client = speech.SpeechClient()

            # Configure recognition
            audio = speech.RecognitionAudio(content=content)
            config = speech.RecognitionConfig(
                encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
                sample_rate_hertz=16000,
                language_code=language_code,
                enable_automatic_punctuation=enable_automatic_punctuation,
                enable_word_time_offsets=True,
                model="latest_long",
            )

            # Perform transcription
            logger.info("Sending request to Google Speech-to-Text API...")
            response = client.recognize(config=config, audio=audio)

            # Extract results
            if not response.results:
                logger.warning("No transcription results returned")
                return {
                    "transcript": "",
                    "confidence": 0.0,
                    "words": [],
                    "duration_seconds": 0,
                }

            # Get best alternative from first result
            result = response.results[0]
            alternative = result.alternatives[0]

            # Extract word timings
            words = []
            for word_info in alternative.words:
                words.append({
                    "word": word_info.word,
                    "start_time": word_info.start_time.total_seconds(),
                    "end_time": word_info.end_time.total_seconds(),
                })

            transcript_data = {
                "transcript": alternative.transcript,
                "confidence": alternative.confidence,
                "words": words,
                "duration_seconds": words[-1]["end_time"] if words else 0,
            }

            logger.info(f"Transcription completed: {len(alternative.transcript)} chars, confidence: {alternative.confidence:.2f}")
            return transcript_data

        except FileNotFoundError:
            logger.error(f"Audio file not found: {audio_file_path}")
            raise AIAnalysisError("Audio file not found")
        except Exception as e:
            logger.error(f"Speech-to-text failed: {e}")
            raise AIAnalysisError(f"Transcription failed: {str(e)}")

    async def transcribe_long_audio(
        self,
        audio_file_path: str,
        language_code: str = "en-US",
    ) -> dict:
        """
        Transcribe long audio files (>1 minute) using long-running recognition.
        
        For production, this should upload to GCS and use long-running operations.
        """
        logger.info(f"Long audio transcription: {audio_file_path}")

        if settings.MOCK_AI_SERVICES:
            await asyncio.sleep(5)
            return await self._mock_transcribe(audio_file_path, long=True)

        try:
            client = speech.SpeechClient()

            with open(audio_file_path, "rb") as audio_file:
                content = audio_file.read()

            audio = speech.RecognitionAudio(content=content)
            config = speech.RecognitionConfig(
                encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
                sample_rate_hertz=16000,
                language_code=language_code,
                enable_automatic_punctuation=True,
                enable_word_time_offsets=True,
                model="latest_long",
            )

            # Use long-running recognition for files > 1 minute
            operation = client.long_running_recognize(config=config, audio=audio)
            logger.info("Waiting for long-running transcription to complete...")
            
            response = operation.result(timeout=settings.STT_TIMEOUT)

            # Combine all results
            transcript = ""
            all_words = []
            
            for result in response.results:
                alternative = result.alternatives[0]
                transcript += alternative.transcript + " "
                
                for word_info in alternative.words:
                    all_words.append({
                        "word": word_info.word,
                        "start_time": word_info.start_time.total_seconds(),
                        "end_time": word_info.end_time.total_seconds(),
                    })

            return {
                "transcript": transcript.strip(),
                "confidence": response.results[0].alternatives[0].confidence if response.results else 0.0,
                "words": all_words,
                "duration_seconds": all_words[-1]["end_time"] if all_words else 0,
            }

        except Exception as e:
            logger.error(f"Long audio transcription failed: {e}")
            raise AIAnalysisError(f"Long transcription failed: {str(e)}")

    async def _mock_transcribe(self, audio_file_path: str, long: bool = False) -> dict:
        """Generate mock transcription for development."""
        filename = os.path.basename(audio_file_path)
        
        if long:
            transcript = (
                "Thank you everyone for joining today's meeting. "
                "I wanted to discuss our Q4 roadmap and the key initiatives we'll be focusing on. "
                "First, we'll be launching the new product feature in November. "
                "Second, we need to finalize the marketing strategy by end of October. "
                "Third, let's schedule a follow-up meeting next week to review the timeline. "
                "Does anyone have questions or concerns? Please feel free to reach out."
            )
        else:
            transcript = f"This is a mock transcription of the audio file {filename}. The meeting discussed important topics and decisions were made."

        # Generate mock word timings
        words = []
        current_time = 0.0
        for word in transcript.split():
            word_duration = len(word) * 0.1  # Approximate duration
            words.append({
                "word": word,
                "start_time": current_time,
                "end_time": current_time + word_duration,
            })
            current_time += word_duration + 0.1  # Add pause between words

        return {
            "transcript": transcript,
            "confidence": 0.95,
            "words": words,
            "duration_seconds": current_time,
        }


# Singleton instance
speech_service = SpeechToTextService()
