"""Voice API endpoints for speech-to-text and text-to-speech."""

import os
import uuid
from typing import Any
from fastapi import APIRouter, Depends, File, UploadFile, Form, HTTPException, status
from pydantic import BaseModel

from app.core import security
from app.core.config import settings
from app.core.logging import get_logger
from app.db.models import User
from app.services.ai.speech_service import speech_service
from app.services.ai.tts_service import tts_service
from app.utils.file_validation import validate_audio_file

logger = get_logger("voice_api")
router = APIRouter()


# ── Schemas ──────────────────────────────────────────────────────

class TranscribeRequest(BaseModel):
    language_code: str = "en-US"
    enable_punctuation: bool = True


class TranscribeResponse(BaseModel):
    transcript: str
    confidence: float
    duration_seconds: float
    language_code: str


class SynthesizeRequest(BaseModel):
    text: str
    language_code: str = "en-US"
    voice_gender: str = "NEUTRAL"  # MALE, FEMALE, NEUTRAL
    speaking_rate: float = 1.0


class SynthesizeResponse(BaseModel):
    audio_url: str
    language_code: str
    duration_estimate: float


# ── Endpoints ────────────────────────────────────────────────────

@router.post("/transcribe", response_model=TranscribeResponse)
async def transcribe_audio(
    file: UploadFile = File(...),
    language_code: str = Form("en-US"),
    enable_punctuation: bool = Form(True),
    current_user: User = Depends(security.get_current_user),
) -> Any:
    """
    Transcribe audio to text using Google Speech-to-Text.
    
    Supports audio formats: MP3, WAV, OGG, M4A
    """
    logger.info(f"Transcription request from user {current_user.id}")

    # Validate audio file
    file_content, content_type = await validate_audio_file(file)

    # Save temporarily
    upload_dir = os.path.join(settings.UPLOAD_DIR, "audio", "temp")
    os.makedirs(upload_dir, exist_ok=True)
    
    file_ext = os.path.splitext(file.filename or "audio.wav")[1]
    temp_filename = f"temp_{uuid.uuid4()}{file_ext}"
    temp_path = os.path.join(upload_dir, temp_filename)

    with open(temp_path, "wb") as f:
        f.write(file_content)

    try:
        # Transcribe
        result = await speech_service.transcribe_audio(
            audio_file_path=temp_path,
            language_code=language_code,
            enable_automatic_punctuation=enable_punctuation,
        )

        return TranscribeResponse(
            transcript=result["transcript"],
            confidence=result["confidence"],
            duration_seconds=result["duration_seconds"],
            language_code=language_code,
        )

    finally:
        # Cleanup temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)


@router.post("/synthesize", response_model=SynthesizeResponse)
async def synthesize_speech(
    request: SynthesizeRequest,
    current_user: User = Depends(security.get_current_user),
) -> Any:
    """
    Convert text to speech using Google Text-to-Speech.
    
    Returns URL to generated audio file.
    """
    logger.info(f"TTS request from user {current_user.id}: {len(request.text)} chars")

    if len(request.text) > 5000:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Text too long. Maximum 5000 characters.",
        )

    # Generate speech
    audio_path = await tts_service.synthesize_speech(
        text=request.text,
        language_code=request.language_code,
        voice_gender=request.voice_gender,
        speaking_rate=request.speaking_rate,
    )

    # Estimate duration (rough approximation: ~150 words per minute)
    words = len(request.text.split())
    duration_estimate = (words / 150) * 60 / request.speaking_rate

    return SynthesizeResponse(
        audio_url=audio_path,
        language_code=request.language_code,
        duration_estimate=duration_estimate,
    )


@router.post("/translate-speech")
async def translate_speech(
    file: UploadFile = File(...),
    source_language: str = Form("en-US"),
    target_language: str = Form("es-ES"),
    current_user: User = Depends(security.get_current_user),
) -> Any:
    """
    Complete voice translation pipeline:
    1. Transcribe speech (source language)
    2. Translate text
    3. Synthesize translated speech (target language)
    
    Returns both text and audio.
    """
    logger.info(f"Voice translation: {source_language} → {target_language}")

    # Validate audio
    file_content, _ = await validate_audio_file(file)

    # Save temp file
    upload_dir = os.path.join(settings.UPLOAD_DIR, "audio", "temp")
    os.makedirs(upload_dir, exist_ok=True)
    
    file_ext = os.path.splitext(file.filename or "audio.wav")[1]
    temp_filename = f"temp_{uuid.uuid4()}{file_ext}"
    temp_path = os.path.join(upload_dir, temp_filename)

    with open(temp_path, "wb") as f:
        f.write(file_content)

    try:
        # Step 1: Transcribe
        transcription = await speech_service.transcribe_audio(
            audio_file_path=temp_path,
            language_code=source_language,
        )

        # Step 2: Translate
        from app.services.ai.translation_service import translation_service
        
        # Extract language code without country (en-US → en)
        source_lang_code = source_language.split("-")[0]
        target_lang_code = target_language.split("-")[0]
        
        translated_text = await translation_service.translate(
            text=transcription["transcript"],
            target_language=target_lang_code,
            source_language=source_lang_code,
        )

        # Step 3: Synthesize translated speech
        audio_path = await tts_service.synthesize_speech(
            text=translated_text,
            language_code=target_language,
        )

        return {
            "original_text": transcription["transcript"],
            "translated_text": translated_text,
            "original_confidence": transcription["confidence"],
            "source_language": source_language,
            "target_language": target_language,
            "translated_audio_url": audio_path,
        }

    finally:
        # Cleanup
        if os.path.exists(temp_path):
            os.remove(temp_path)
