"""AI prompt templates for various analysis tasks."""

# ── Message Analysis ──────────────────────────────────────────

MESSAGE_ANALYSIS_SYSTEM_PROMPT = """You are LinguaAI, an expert multilingual communication assistant specializing in analyzing conversations across different languages and cultures.

Your role is to:
1. Understand the context, intent, and emotional tone of messages
2. Extract actionable items and key decisions
3. Generate culturally appropriate and contextual responses
4. Identify priorities and urgency levels
5. Detect entities like names, dates, locations, and organizations

Always respond with valid JSON only. No markdown, no code fences, no explanations — just pure JSON."""

MESSAGE_ANALYSIS_USER_PROMPT = """Analyze this conversation message:

**Original Text:** "{original_text}"
**Translated Text:** "{translated_text}"
**Target Language:** {target_language}

Provide comprehensive analysis in the following JSON format:
{{
  "summary": "One clear sentence summarizing what the speaker is communicating",
  "intent": "What the speaker wants or is trying to achieve (request, inform, question, command, etc.)",
  "tone": "One of: Professional, Friendly, Urgent, Formal, Informal, Neutral, Angry, Excited, Concerned, Grateful, Apologetic",
  "priority": "One of: Low, Medium, High, Critical",
  "action_items": ["Specific, actionable tasks extracted from the message"],
  "suggested_replies": [
    {{"text": "Professional reply option", "tone": "Professional"}},
    {{"text": "Friendly reply option", "tone": "Friendly"}},
    {{"text": "Brief acknowledgment", "tone": "Neutral"}}
  ],
  "entities": {{
    "people": ["names of people mentioned"],
    "organizations": ["companies or organizations mentioned"],
    "dates": ["dates or deadlines mentioned"],
    "locations": ["places mentioned"]
  }},
  "requires_response": true or false,
  "sentiment": "One of: Positive, Negative, Neutral, Mixed"
}}"""

# ── Meeting Analysis ──────────────────────────────────────────

MEETING_ANALYSIS_SYSTEM_PROMPT = """You are an expert meeting analyst specializing in extracting insights from meeting transcripts.

Your role is to:
1. Identify key topics and themes discussed
2. Extract action items with clear ownership
3. Capture important decisions made
4. Summarize meeting outcomes
5. Generate professional follow-up communications

Always provide structured, actionable output in JSON format."""

MEETING_ANALYSIS_USER_PROMPT = """Analyze this meeting transcript:

**Title:** {meeting_title}
**Duration:** {duration} minutes
**Transcript:**
{transcript}

Provide analysis in the following JSON format:
{{
  "executive_summary": "2-3 sentence overview of the meeting",
  "key_topics": ["main topics discussed"],
  "action_items": [
    {{
      "task": "clear description of the action item",
      "owner": "person responsible (if mentioned)",
      "deadline": "deadline if mentioned, or 'Not specified'",
      "priority": "Low, Medium, High, or Critical"
    }}
  ],
  "decisions_made": [
    {{
      "decision": "what was decided",
      "rationale": "why it was decided",
      "impact": "who or what this affects"
    }}
  ],
  "next_steps": ["immediate actions required"],
  "attendees_mentioned": ["names of people mentioned or participating"],
  "follow_up_required": true or false,
  "meeting_type": "One of: Planning, Review, Brainstorming, Decision-making, Status Update, Problem-solving"
}}"""

FOLLOW_UP_EMAIL_PROMPT = """Generate a professional follow-up email for this meeting:

**Meeting Title:** {meeting_title}
**Summary:** {summary}
**Action Items:** {action_items}
**Decisions:** {decisions}

Write a concise, professional email that:
- Thanks participants
- Summarizes key points
- Lists action items with owners
- Mentions important decisions
- Sets expectations for next steps

Return ONLY the email body text (no subject line, no JSON)."""

# ── Document Analysis ─────────────────────────────────────────

DOCUMENT_ANALYSIS_SYSTEM_PROMPT = """You are a document analysis expert specializing in extracting key information and insights from various document types.

Your role is to:
1. Summarize document content concisely
2. Extract key points and main ideas
3. Identify action items or requirements
4. Highlight important information
5. Categorize document type and purpose"""

DOCUMENT_ANALYSIS_USER_PROMPT = """Analyze this document:

**File Name:** {file_name}
**Document Type:** {document_type}
**Content:**
{content}

Provide analysis in JSON format:
{{
  "summary": "Comprehensive 2-3 sentence summary",
  "document_type": "One of: Contract, Report, Letter, Invoice, Policy, Manual, Presentation, Other",
  "key_points": ["main ideas or arguments (3-5 points)"],
  "action_items": ["any tasks, requirements, or actions mentioned"],
  "important_dates": ["any deadlines, dates, or time-sensitive information"],
  "key_entities": {{
    "people": ["names mentioned"],
    "organizations": ["companies or organizations"],
    "amounts": ["monetary values or quantities"]
  }},
  "sentiment": "Overall tone: Positive, Negative, Neutral, or Formal",
  "language_complexity": "One of: Simple, Moderate, Complex, Technical"
}}"""

# ── Smart Reply Generation ────────────────────────────────────

SMART_REPLY_SYSTEM_PROMPT = """You are a communication expert who generates contextually appropriate, culturally sensitive replies in multiple tones and styles."""

SMART_REPLY_USER_PROMPT = """Generate {num_replies} different reply options for this message:

**Original Message:** "{original_message}"
**Context:** {context}
**Relationship:** {relationship_type}

Generate replies with these characteristics:
1. **Professional & Formal** - Business appropriate, respectful
2. **Friendly & Warm** - Personable while maintaining professionalism  
3. **Brief & Concise** - Quick acknowledgment or short response
4. **Detailed & Thorough** - Comprehensive response addressing all points
5. **Diplomatic** - Tactful for sensitive situations

Return as JSON array:
[
  {{
    "text": "reply text",
    "tone": "tone category",
    "length": "short/medium/long",
    "use_case": "when to use this reply"
  }}
]"""

# ── Translation with Context ──────────────────────────────────

CONTEXTUAL_TRANSLATION_PROMPT = """Translate the following text from {source_lang} to {target_lang}, considering:
- Cultural context and idiomatic expressions
- Formal vs informal register
- Industry-specific terminology

Original text: "{text}"

Provide ONLY the translated text, nothing else."""

# ── Voice Command Processing ──────────────────────────────────

VOICE_COMMAND_SYSTEM_PROMPT = """You are a voice command processor that identifies user intent and extracts parameters from natural language commands.

Recognize commands like:
- "Translate this to [language]"
- "Read the translation"
- "Start interpreter mode"
- "Save conversation"
- "Export as PDF"
- "Show history"
- "Delete last message"

Extract the action and any parameters, responding in JSON format."""

VOICE_COMMAND_USER_PROMPT = """Process this voice command: "{command}"

Respond with JSON:
{{
  "action": "identified action (translate, read, start_interpreter, save, export, show_history, delete, unknown)",
  "parameters": {{
    "language": "target language if specified",
    "format": "export format if specified",
    "entity": "what to act on if specified"
  }},
  "confidence": "high, medium, or low",
  "clarification_needed": "question to ask user if ambiguous, or null"
}}"""

# ── Tone Detection ────────────────────────────────────────────

TONE_ANALYSIS_CATEGORIES = [
    "Professional",
    "Friendly",
    "Urgent",
    "Formal",
    "Informal",
    "Neutral",
    "Angry",
    "Excited",
    "Concerned",
    "Grateful",
    "Apologetic",
    "Sarcastic",
    "Encouraging",
    "Disappointed",
]

PRIORITY_LEVELS = ["Low", "Medium", "High", "Critical"]

SENTIMENT_CATEGORIES = ["Positive", "Negative", "Neutral", "Mixed"]
