"""Celery background tasks for LinguaAI."""

import asyncio
from uuid import UUID

from app.worker.celery_app import celery_app
from app.core.logging import get_logger
from app.core.config import settings

logger = get_logger("worker.tasks")


def run_async(coro):
    """Helper to run async functions in Celery tasks."""
    loop = asyncio.get_event_loop()
    return loop.run_until_complete(coro)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def process_meeting(self, meeting_id: str):
    """
    Process an uploaded meeting audio file:
    1. Transcribe using Speech-to-Text
    2. Translate the transcript
    3. Generate summary, action items, and follow-up email
    4. Update the meeting record in the database
    """
    logger.info(f"Processing meeting: {meeting_id}")

    try:
        return run_async(_process_meeting_async(meeting_id))
    except Exception as exc:
        logger.error(f"Meeting processing failed: {meeting_id} — {exc}")
        raise self.retry(exc=exc)


async def _process_meeting_async(meeting_id: str):
    """Async implementation of meeting processing."""
    from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
    from sqlalchemy.future import select
    from app.db.models import Meeting
    from app.services.ai.speech_service import speech_service
    from app.services.ai.translation_service import translation_service
    from app.services.ai.gemini_service import gemini_service

    # Create async session
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with AsyncSessionLocal() as session:
        # 1. Load meeting record
        result = await session.execute(select(Meeting).filter(Meeting.id == UUID(meeting_id)))
        meeting = result.scalars().first()

        if not meeting:
            logger.error(f"Meeting not found: {meeting_id}")
            return {"status": "failed", "error": "Meeting not found"}

        meeting.status = "processing"
        await session.commit()

        try:
            # 2. Transcribe audio
            logger.info(f"Transcribing audio: {meeting.audio_file_url}")
            transcription = await speech_service.transcribe_long_audio(
                audio_file_path=meeting.audio_file_url,
                language_code=meeting.source_lang or "en-US",
            )

            meeting.transcript = transcription["transcript"]
            duration_seconds = transcription["duration_seconds"]
            if duration_seconds:
                meeting.duration_seconds = int(duration_seconds)

            # 3. Translate transcript if target language specified
            if meeting.target_lang and meeting.target_lang != meeting.source_lang:
                logger.info(f"Translating transcript to {meeting.target_lang}")
                source_code = meeting.source_lang.split("-")[0] if meeting.source_lang else "en"
                target_code = meeting.target_lang.split("-")[0]

                translated = await translation_service.translate(
                    text=transcription["transcript"],
                    target_language=target_code,
                    source_language=source_code,
                )
                meeting.translated_transcript = translated

            # 4. AI analysis
            logger.info("Generating AI analysis...")
            analysis = await gemini_service.analyze_meeting(
                meeting_title=meeting.title,
                transcript=meeting.transcript,
                duration_minutes=int(duration_seconds / 60) if duration_seconds else 30,
            )

            meeting.summary = analysis.get("executive_summary")
            meeting.action_items = analysis.get("action_items", [])
            meeting.key_decisions = analysis.get("decisions_made", [])

            # 5. Generate follow-up email
            if meeting.summary and meeting.action_items:
                logger.info("Generating follow-up email...")
                email = await gemini_service.generate_follow_up_email(
                    meeting_title=meeting.title,
                    summary=meeting.summary,
                    action_items=meeting.action_items,
                    decisions=meeting.key_decisions or [],
                )
                meeting.follow_up_email = email

            meeting.status = "completed"
            await session.commit()

            logger.info(f"Meeting processed successfully: {meeting_id}")
            return {"status": "completed", "meeting_id": meeting_id}

        except Exception as e:
            meeting.status = "failed"
            await session.commit()
            logger.error(f"Meeting processing error: {e}")
            raise


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def process_document(self, document_id: str):
    """
    Process an uploaded document:
    1. Extract text (PDF/DOCX parsing or OCR for images)
    2. Translate extracted text
    3. Generate summary, key points, and action items
    4. Update the document record in the database
    """
    logger.info(f"Processing document: {document_id}")

    try:
        return run_async(_process_document_async(document_id))
    except Exception as exc:
        logger.error(f"Document processing failed: {document_id} — {exc}")
        raise self.retry(exc=exc)


async def _process_document_async(document_id: str):
    """Async implementation of document processing."""
    from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
    from sqlalchemy.future import select
    from app.db.models import Document
    from app.services.ai.vision_service import vision_service
    from app.services.ai.translation_service import translation_service
    from app.services.ai.gemini_service import gemini_service
    from app.utils.document_extractors import extract_pdf_text, extract_docx_text

    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with AsyncSessionLocal() as session:
        # 1. Load document record
        result = await session.execute(select(Document).filter(Document.id == UUID(document_id)))
        document = result.scalars().first()

        if not document:
            logger.error(f"Document not found: {document_id}")
            return {"status": "failed", "error": "Document not found"}

        document.status = "processing"
        await session.commit()

        try:
            # 2. Extract text based on file type
            extracted_text = ""

            if document.file_type in ["pdf", "application/pdf"]:
                logger.info("Extracting text from PDF...")
                extracted_text = extract_pdf_text(document.file_url)

            elif document.file_type in ["docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"]:
                logger.info("Extracting text from DOCX...")
                extracted_text = extract_docx_text(document.file_url)

            elif document.file_type == "image":
                logger.info("Performing OCR on image...")
                ocr_result = await vision_service.extract_text_from_image(
                    image_path=document.file_url,
                    language_hints=[document.source_lang] if document.source_lang else None,
                )
                extracted_text = ocr_result["full_text"]

            elif document.file_type in ["txt", "text/plain"]:
                logger.info("Reading plain text file...")
                with open(document.file_url, "r", encoding="utf-8") as f:
                    extracted_text = f.read()

            document.extracted_text = extracted_text

            # 3. Translate if target language specified
            if document.target_lang and document.source_lang != document.target_lang:
                logger.info(f"Translating document to {document.target_lang}")
                translated = await translation_service.translate(
                    text=extracted_text[:15000],  # Limit length
                    target_language=document.target_lang,
                    source_language=document.source_lang,
                )
                document.translated_text = translated

            # 4. AI analysis
            logger.info("Generating document analysis...")
            analysis = await gemini_service.analyze_document(
                file_name=document.file_name,
                content=extracted_text[:15000],
                document_type=document.file_type,
            )

            document.summary = analysis.get("summary")
            document.key_points = analysis.get("key_points", [])
            document.action_items = analysis.get("action_items", [])

            document.status = "completed"
            await session.commit()

            logger.info(f"Document processed successfully: {document_id}")
            return {"status": "completed", "document_id": document_id}

        except Exception as e:
            document.status = "failed"
            await session.commit()
            logger.error(f"Document processing error: {e}")
            raise
