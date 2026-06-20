"""Google Gemini AI service for advanced language analysis."""

import json
import asyncio
from typing import Optional, Dict, Any
import httpx

from app.core.config import settings
from app.core.logging import get_logger
from app.core.exceptions import AIAnalysisError
from app.services.ai.prompt_templates import (
    MESSAGE_ANALYSIS_SYSTEM_PROMPT,
    MESSAGE_ANALYSIS_USER_PROMPT,
    MEETING_ANALYSIS_SYSTEM_PROMPT,
    MEETING_ANALYSIS_USER_PROMPT,
    FOLLOW_UP_EMAIL_PROMPT,
    DOCUMENT_ANALYSIS_SYSTEM_PROMPT,
    DOCUMENT_ANALYSIS_USER_PROMPT,
    SMART_REPLY_SYSTEM_PROMPT,
    SMART_REPLY_USER_PROMPT,
    VOICE_COMMAND_SYSTEM_PROMPT,
    VOICE_COMMAND_USER_PROMPT,
)

logger = get_logger("gemini_service")


class GeminiService:
    """Service for Google Gemini AI interactions."""

    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.base_url = "https://generativelanguage.googleapis.com/v1beta"
        self.model = "gemini-pro"
        self.timeout = settings.AI_REQUEST_TIMEOUT

    async def _make_request(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.3,
        max_tokens: int = 1024,
    ) -> str:
        """Make a request to Gemini API."""
        if settings.MOCK_AI_SERVICES:
            logger.debug("Using mock Gemini service")
            await asyncio.sleep(0.5)  # Simulate API latency
            return self._generate_mock_response(prompt)

        if not self.api_key:
            raise AIAnalysisError("Gemini API key not configured")

        url = f"{self.base_url}/models/{self.model}:generateContent?key={self.api_key}"
        
        # Combine system and user prompts
        full_prompt = prompt
        if system_prompt:
            full_prompt = f"{system_prompt}\n\n{prompt}"

        payload = {
            "contents": [{
                "parts": [{"text": full_prompt}]
            }],
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_tokens,
                "topP": 0.8,
                "topK": 10,
            },
            "safetySettings": [
                {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
                {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
                {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
                {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
            ]
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(url, json=payload)
                response.raise_for_status()
                
                result = response.json()
                text = result["candidates"][0]["content"]["parts"][0]["text"]
                logger.debug(f"Gemini response received: {len(text)} chars")
                return text.strip()

        except httpx.HTTPStatusError as e:
            logger.error(f"Gemini API HTTP error: {e}")
            raise AIAnalysisError(f"Gemini API error: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Gemini API request failed: {e}")
            raise AIAnalysisError(f"Gemini request failed: {str(e)}")

    def _parse_json_response(self, text: str) -> Dict[str, Any]:
        """Parse JSON from AI response, handling markdown code blocks."""
        # Strip markdown code fences if present
        text = text.strip()
        if text.startswith("```"):
            # Remove opening fence
            text = text.split("\n", 1)[1] if "\n" in text else text[3:]
            # Remove closing fence
            text = text.rsplit("```", 1)[0]
        
        # Remove "json" language identifier
        if text.startswith("json"):
            text = text[4:].strip()

        try:
            return json.loads(text.strip())
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON: {e}\nText: {text[:200]}")
            raise AIAnalysisError("Invalid JSON response from AI")

    async def analyze_message(
        self,
        original_text: str,
        translated_text: str,
        target_language: str,
    ) -> Dict[str, Any]:
        """
        Analyze a conversation message with comprehensive insights.
        
        Returns:
            Dict with summary, intent, tone, action_items, suggested_replies, etc.
        """
        logger.info("Analyzing message with Gemini")
        
        prompt = MESSAGE_ANALYSIS_USER_PROMPT.format(
            original_text=original_text,
            translated_text=translated_text,
            target_language=target_language,
        )
        
        response = await self._make_request(
            prompt=prompt,
            system_prompt=MESSAGE_ANALYSIS_SYSTEM_PROMPT,
            temperature=0.3,
            max_tokens=1024,
        )
        
        return self._parse_json_response(response)

    async def analyze_meeting(
        self,
        meeting_title: str,
        transcript: str,
        duration_minutes: int,
    ) -> Dict[str, Any]:
        """
        Analyze meeting transcript.
        
        Returns:
            Dict with summary, action_items, decisions, etc.
        """
        logger.info(f"Analyzing meeting: {meeting_title}")
        
        prompt = MEETING_ANALYSIS_USER_PROMPT.format(
            meeting_title=meeting_title,
            duration=duration_minutes,
            transcript=transcript[:10000],  # Limit to avoid token limits
        )
        
        response = await self._make_request(
            prompt=prompt,
            system_prompt=MEETING_ANALYSIS_SYSTEM_PROMPT,
            temperature=0.2,
            max_tokens=2048,
        )
        
        return self._parse_json_response(response)

    async def generate_follow_up_email(
        self,
        meeting_title: str,
        summary: str,
        action_items: list,
        decisions: list,
    ) -> str:
        """Generate professional follow-up email for meeting."""
        logger.info("Generating follow-up email")
        
        prompt = FOLLOW_UP_EMAIL_PROMPT.format(
            meeting_title=meeting_title,
            summary=summary,
            action_items=json.dumps(action_items, indent=2),
            decisions=json.dumps(decisions, indent=2),
        )
        
        response = await self._make_request(
            prompt=prompt,
            temperature=0.4,
            max_tokens=1024,
        )
        
        return response

    async def analyze_document(
        self,
        file_name: str,
        content: str,
        document_type: str = "unknown",
    ) -> Dict[str, Any]:
        """
        Analyze document content.
        
        Returns:
            Dict with summary, key_points, action_items, etc.
        """
        logger.info(f"Analyzing document: {file_name}")
        
        prompt = DOCUMENT_ANALYSIS_USER_PROMPT.format(
            file_name=file_name,
            document_type=document_type,
            content=content[:15000],  # Limit content length
        )
        
        response = await self._make_request(
            prompt=prompt,
            system_prompt=DOCUMENT_ANALYSIS_SYSTEM_PROMPT,
            temperature=0.3,
            max_tokens=1536,
        )
        
        return self._parse_json_response(response)

    async def generate_smart_replies(
        self,
        original_message: str,
        context: str = "",
        relationship_type: str = "professional",
        num_replies: int = 3,
    ) -> list[Dict[str, str]]:
        """Generate contextually appropriate reply options."""
        logger.info("Generating smart replies")
        
        prompt = SMART_REPLY_USER_PROMPT.format(
            num_replies=num_replies,
            original_message=original_message,
            context=context,
            relationship_type=relationship_type,
        )
        
        response = await self._make_request(
            prompt=prompt,
            system_prompt=SMART_REPLY_SYSTEM_PROMPT,
            temperature=0.6,
            max_tokens=800,
        )
        
        parsed = self._parse_json_response(response)
        return parsed if isinstance(parsed, list) else parsed.get("replies", [])

    async def process_voice_command(self, command: str) -> Dict[str, Any]:
        """Process natural language voice command."""
        logger.info(f"Processing voice command: {command[:50]}")
        
        prompt = VOICE_COMMAND_USER_PROMPT.format(command=command)
        
        response = await self._make_request(
            prompt=prompt,
            system_prompt=VOICE_COMMAND_SYSTEM_PROMPT,
            temperature=0.1,
            max_tokens=256,
        )
        
        return self._parse_json_response(response)

    def _generate_mock_response(self, prompt: str) -> str:
        """Generate mock responses for development."""
        if "message" in prompt.lower() or "conversation" in prompt.lower():
            return json.dumps({
                "summary": "The speaker is discussing project deadlines and requesting confirmation.",
                "intent": "Request confirmation before Friday deadline",
                "tone": "Professional",
                "priority": "High",
                "action_items": [
                    "Review project timeline",
                    "Confirm attendance by Friday"
                ],
                "suggested_replies": [
                    {"text": "Thank you for the update. I'll confirm by Friday.", "tone": "Professional"},
                    {"text": "Got it! I'll review and get back to you soon.", "tone": "Friendly"},
                    {"text": "Acknowledged.", "tone": "Neutral"}
                ],
                "entities": {
                    "people": [],
                    "organizations": [],
                    "dates": ["Friday"],
                    "locations": []
                },
                "requires_response": True,
                "sentiment": "Neutral"
            })
        
        elif "meeting" in prompt.lower():
            return json.dumps({
                "executive_summary": "Team discussed Q4 roadmap and assigned key deliverables.",
                "key_topics": ["Q4 Planning", "Resource Allocation", "Timeline Review"],
                "action_items": [
                    {
                        "task": "Draft Q4 project plan",
                        "owner": "Project Lead",
                        "deadline": "Next week",
                        "priority": "High"
                    }
                ],
                "decisions_made": [
                    {
                        "decision": "Prioritize mobile app development",
                        "rationale": "Market demand and user feedback",
                        "impact": "Development team allocation"
                    }
                ],
                "next_steps": ["Schedule follow-up", "Share meeting notes"],
                "attendees_mentioned": ["Team Lead", "Developers"],
                "follow_up_required": True,
                "meeting_type": "Planning"
            })
        
        elif "document" in prompt.lower():
            return json.dumps({
                "summary": "Document outlines project requirements and timeline expectations.",
                "document_type": "Report",
                "key_points": [
                    "Project scope defined",
                    "Timeline set for 3 months",
                    "Budget allocated"
                ],
                "action_items": ["Review requirements", "Approve budget"],
                "important_dates": ["Start date: Next month"],
                "key_entities": {
                    "people": [],
                    "organizations": [],
                    "amounts": []
                },
                "sentiment": "Formal",
                "language_complexity": "Moderate"
            })
        
        return json.dumps({"response": "Mock AI response"})


# Singleton instance
gemini_service = GeminiService()
