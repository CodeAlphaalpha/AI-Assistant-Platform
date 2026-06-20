"""Document text extraction utilities for PDF and DOCX files."""

import PyPDF2
import docx
from typing import Optional

from app.core.logging import get_logger

logger = get_logger("document_extractors")


def extract_pdf_text(pdf_path: str) -> str:
    """
    Extract text from PDF file.
    
    Args:
        pdf_path: Path to PDF file
    
    Returns:
        Extracted text content
    """
    logger.info(f"Extracting text from PDF: {pdf_path}")

    try:
        text_content = []

        with open(pdf_path, "rb") as file:
            pdf_reader = PyPDF2.PdfReader(file)
            num_pages = len(pdf_reader.pages)

            logger.info(f"PDF has {num_pages} pages")

            for page_num in range(num_pages):
                page = pdf_reader.pages[page_num]
                text = page.extract_text()

                if text.strip():
                    text_content.append(text)

        full_text = "\n\n".join(text_content)
        logger.info(f"Extracted {len(full_text)} characters from PDF")

        return full_text

    except Exception as e:
        logger.error(f"PDF extraction failed: {e}")
        raise


def extract_docx_text(docx_path: str) -> str:
    """
    Extract text from DOCX file.
    
    Args:
        docx_path: Path to DOCX file
    
    Returns:
        Extracted text content
    """
    logger.info(f"Extracting text from DOCX: {docx_path}")

    try:
        doc = docx.Document(docx_path)

        # Extract paragraphs
        paragraphs = []
        for para in doc.paragraphs:
            if para.text.strip():
                paragraphs.append(para.text)

        # Extract tables
        tables_text = []
        for table in doc.tables:
            table_data = []
            for row in table.rows:
                row_data = [cell.text.strip() for cell in row.cells]
                table_data.append(" | ".join(row_data))
            tables_text.append("\n".join(table_data))

        # Combine all text
        full_text = "\n\n".join(paragraphs)

        if tables_text:
            full_text += "\n\n" + "\n\n".join(tables_text)

        logger.info(f"Extracted {len(full_text)} characters from DOCX")

        return full_text

    except Exception as e:
        logger.error(f"DOCX extraction failed: {e}")
        raise


def extract_text_with_pdfplumber(pdf_path: str) -> str:
    """
    Alternative PDF extraction using pdfplumber (better for complex PDFs).
    
    Args:
        pdf_path: Path to PDF file
    
    Returns:
        Extracted text content
    """
    try:
        import pdfplumber

        logger.info(f"Extracting text with pdfplumber: {pdf_path}")

        text_content = []

        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    text_content.append(text)

        full_text = "\n\n".join(text_content)
        logger.info(f"Extracted {len(full_text)} characters with pdfplumber")

        return full_text

    except ImportError:
        logger.warning("pdfplumber not available, falling back to PyPDF2")
        return extract_pdf_text(pdf_path)
    except Exception as e:
        logger.error(f"pdfplumber extraction failed: {e}")
        raise
