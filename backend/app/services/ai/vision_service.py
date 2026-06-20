"""Google Vision API service for OCR and image analysis."""

import asyncio
from typing import Optional, List, Dict
from google.cloud import vision

from app.core.config import settings
from app.core.logging import get_logger
from app.core.exceptions import AIAnalysisError

logger = get_logger("vision_service")


class VisionService:
    """Service for OCR and image analysis using Google Cloud Vision API."""

    def __init__(self):
        self.timeout = settings.AI_REQUEST_TIMEOUT

    async def extract_text_from_image(
        self,
        image_path: str,
        language_hints: Optional[List[str]] = None,
    ) -> Dict:
        """
        Extract text from image using OCR.
        
        Args:
            image_path: Path to image file
            language_hints: List of language codes to improve accuracy (e.g., ['en', 'es'])
        
        Returns:
            Dict with extracted text, confidence, and bounding boxes
        """
        logger.info(f"Extracting text from image: {image_path}")

        if settings.MOCK_AI_SERVICES:
            await asyncio.sleep(1.5)
            return self._mock_ocr(image_path)

        try:
            # Initialize client
            client = vision.ImageAnnotatorClient()

            # Read image file
            with open(image_path, "rb") as image_file:
                content = image_file.read()

            image = vision.Image(content=content)

            # Configure image context if language hints provided
            image_context = None
            if language_hints:
                image_context = vision.ImageContext(language_hints=language_hints)

            # Perform text detection
            logger.info("Sending request to Google Vision API...")
            response = client.text_detection(image=image, image_context=image_context)

            if response.error.message:
                raise AIAnalysisError(f"Vision API error: {response.error.message}")

            # Extract text annotations
            texts = response.text_annotations

            if not texts:
                logger.warning("No text found in image")
                return {
                    "full_text": "",
                    "blocks": [],
                    "confidence": 0.0,
                    "language": None,
                }

            # First annotation contains full text
            full_text = texts[0].description

            # Extract individual text blocks with bounding boxes
            blocks = []
            for text in texts[1:]:  # Skip first one (full text)
                vertices = [(vertex.x, vertex.y) for vertex in text.bounding_poly.vertices]
                blocks.append({
                    "text": text.description,
                    "bounding_box": vertices,
                    "confidence": 1.0,  # Vision API doesn't provide per-block confidence
                })

            # Detect language
            detected_language = None
            if texts and hasattr(texts[0], "locale"):
                detected_language = texts[0].locale

            result = {
                "full_text": full_text,
                "blocks": blocks,
                "confidence": 0.95,  # Overall confidence estimate
                "language": detected_language,
            }

            logger.info(f"OCR completed: {len(full_text)} chars, {len(blocks)} blocks")
            return result

        except FileNotFoundError:
            logger.error(f"Image file not found: {image_path}")
            raise AIAnalysisError("Image file not found")
        except Exception as e:
            logger.error(f"OCR extraction failed: {e}")
            raise AIAnalysisError(f"OCR failed: {str(e)}")

    async def detect_document_text(
        self,
        image_path: str,
        language_hints: Optional[List[str]] = None,
    ) -> Dict:
        """
        Perform dense document text detection (better for PDFs and documents).
        
        This method is optimized for documents with dense text.
        """
        logger.info(f"Detecting document text: {image_path}")

        if settings.MOCK_AI_SERVICES:
            await asyncio.sleep(2)
            return self._mock_document_ocr(image_path)

        try:
            client = vision.ImageAnnotatorClient()

            with open(image_path, "rb") as image_file:
                content = image_file.read()

            image = vision.Image(content=content)

            image_context = None
            if language_hints:
                image_context = vision.ImageContext(language_hints=language_hints)

            # Use document_text_detection for better OCR on documents
            response = client.document_text_detection(image=image, image_context=image_context)

            if response.error.message:
                raise AIAnalysisError(f"Vision API error: {response.error.message}")

            # Extract document structure
            document = response.full_text_annotation

            if not document:
                return {
                    "full_text": "",
                    "pages": [],
                    "confidence": 0.0,
                }

            full_text = document.text

            # Extract page structure
            pages_data = []
            for page in document.pages:
                page_data = {
                    "width": page.width,
                    "height": page.height,
                    "blocks": [],
                }

                for block in page.blocks:
                    block_text = ""
                    for paragraph in block.paragraphs:
                        for word in paragraph.words:
                            word_text = "".join([symbol.text for symbol in word.symbols])
                            block_text += word_text + " "
                    
                    page_data["blocks"].append({
                        "text": block_text.strip(),
                        "confidence": block.confidence,
                    })

                pages_data.append(page_data)

            result = {
                "full_text": full_text,
                "pages": pages_data,
                "confidence": document.pages[0].blocks[0].confidence if document.pages and document.pages[0].blocks else 0.9,
            }

            logger.info(f"Document OCR completed: {len(full_text)} chars, {len(pages_data)} pages")
            return result

        except Exception as e:
            logger.error(f"Document OCR failed: {e}")
            raise AIAnalysisError(f"Document OCR failed: {str(e)}")

    async def detect_handwriting(self, image_path: str) -> Dict:
        """
        Detect handwritten text in images.
        """
        logger.info(f"Detecting handwriting: {image_path}")

        if settings.MOCK_AI_SERVICES:
            await asyncio.sleep(2)
            return self._mock_handwriting_ocr(image_path)

        try:
            client = vision.ImageAnnotatorClient()

            with open(image_path, "rb") as image_file:
                content = image_file.read()

            image = vision.Image(content=content)

            # Use document text detection with handwriting detection enabled
            response = client.document_text_detection(image=image)

            if response.error.message:
                raise AIAnalysisError(f"Vision API error: {response.error.message}")

            full_text = response.full_text_annotation.text if response.full_text_annotation else ""

            return {
                "text": full_text,
                "confidence": 0.85,  # Handwriting typically has lower confidence
            }

        except Exception as e:
            logger.error(f"Handwriting detection failed: {e}")
            raise AIAnalysisError(f"Handwriting detection failed: {str(e)}")

    def _mock_ocr(self, image_path: str) -> Dict:
        """Generate mock OCR result for development."""
        return {
            "full_text": (
                "Welcome to LinguaAI\n\n"
                "Your AI-powered multilingual assistant for:\n"
                "- Real-time translation\n"
                "- Voice communication\n"
                "- Document processing\n"
                "- Meeting transcription\n\n"
                "Get started today!"
            ),
            "blocks": [
                {"text": "Welcome to LinguaAI", "bounding_box": [(10, 10), (200, 10), (200, 40), (10, 40)], "confidence": 0.98},
                {"text": "Your AI-powered multilingual assistant", "bounding_box": [(10, 50), (300, 50), (300, 70), (10, 70)], "confidence": 0.95},
                {"text": "Real-time translation", "bounding_box": [(20, 90), (180, 90), (180, 110), (20, 110)], "confidence": 0.97},
                {"text": "Voice communication", "bounding_box": [(20, 120), (180, 120), (180, 140), (20, 140)], "confidence": 0.96},
            ],
            "confidence": 0.95,
            "language": "en",
        }

    def _mock_document_ocr(self, image_path: str) -> Dict:
        """Generate mock document OCR result."""
        return {
            "full_text": (
                "PROJECT PROPOSAL\n\n"
                "Title: AI Translation Platform\n"
                "Date: June 20, 2026\n\n"
                "Objective: Develop a comprehensive multilingual communication platform.\n\n"
                "Key Features:\n"
                "1. Real-time translation across 100+ languages\n"
                "2. Voice-to-voice communication\n"
                "3. AI-powered analysis and insights\n"
                "4. Meeting transcription and summarization\n\n"
                "Timeline: 3-4 weeks for initial release\n"
                "Budget: $50,000\n\n"
                "Expected Outcomes:\n"
                "- Improved cross-language communication\n"
                "- Reduced language barriers\n"
                "- Enhanced productivity\n"
            ),
            "pages": [
                {
                    "width": 800,
                    "height": 1100,
                    "blocks": [
                        {"text": "PROJECT PROPOSAL", "confidence": 0.98},
                        {"text": "Title: AI Translation Platform Date: June 20, 2026", "confidence": 0.95},
                        {"text": "Objective: Develop a comprehensive multilingual communication platform.", "confidence": 0.97},
                    ],
                }
            ],
            "confidence": 0.96,
        }

    def _mock_handwriting_ocr(self, image_path: str) -> Dict:
        """Generate mock handwriting OCR result."""
        return {
            "text": "Meeting notes:\n- Discuss Q4 roadmap\n- Review budget\n- Plan team expansion",
            "confidence": 0.82,
        }


# Singleton instance
vision_service = VisionService()
