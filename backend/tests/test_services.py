"""Tests for AI services."""

import pytest
from app.services.ai.translation_service import translation_service
from app.services.ai.gemini_service import gemini_service


@pytest.mark.asyncio
async def test_translation_service():
    """Test translation service with mock mode."""
    result = await translation_service.translate(
        text="Hello world",
        target_language="es",
        source_language="en",
    )
    
    assert result is not None
    assert len(result) > 0
    assert "Spanish" in result or "Translation" in result


@pytest.mark.asyncio
async def test_message_analysis():
    """Test message analysis."""
    result = await gemini_service.analyze_message(
        original_text="We need to schedule a meeting next Friday at 2 PM",
        translated_text="Necesitamos programar una reunión el próximo viernes a las 2 PM",
        target_language="es",
    )
    
    assert "summary" in result
    assert "intent" in result
    assert "tone" in result
    assert "action_items" in result
    assert isinstance(result["action_items"], list)


@pytest.mark.asyncio
async def test_language_detection():
    """Test language detection."""
    lang = await translation_service.detect_language("Bonjour, comment allez-vous?")
    assert lang is not None


def test_supported_languages():
    """Test supported languages list."""
    languages = translation_service.get_supported_languages()
    assert len(languages) > 50
    assert "en" in languages
    assert "es" in languages
    assert "fr" in languages
    assert "de" in languages


def test_language_validation():
    """Test language code validation."""
    assert translation_service.validate_language("en") == True
    assert translation_service.validate_language("es") == True
    assert translation_service.validate_language("invalid") == False
