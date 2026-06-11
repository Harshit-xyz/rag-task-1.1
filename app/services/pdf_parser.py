"""
PDF Text Extraction Service

Uses pdfplumber to extract raw text from PDF files.
pdfplumber provides superior layout-aware text extraction,
handling tables, columns, and complex layouts better than
alternatives like PyMuPDF.
"""

import io
import logging

import pdfplumber

logger = logging.getLogger(__name__)


def extract_text_from_pdf(file_bytes: bytes) -> dict:
    """
    Extract raw text from a PDF file.

    Args:
        file_bytes: The raw bytes of the PDF file.

    Returns:
        dict with keys:
            - text (str): The extracted raw text, pages separated by newlines.
            - page_count (int): Number of pages in the PDF.

    Raises:
        ValueError: If the PDF cannot be opened or contains no extractable text.
    """
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            page_count = len(pdf.pages)

            if page_count == 0:
                raise ValueError("PDF file contains no pages.")

            all_text_parts = []

            for i, page in enumerate(pdf.pages):
                page_text = page.extract_text()

                if page_text:
                    all_text_parts.append(page_text)
                else:
                    logger.warning(f"Page {i + 1}/{page_count}: No text extracted (might be image-based).")

                # Also extract text from tables on this page
                tables = page.extract_tables()
                for table in tables:
                    for row in table:
                        # Filter out None cells and join
                        row_text = " | ".join(cell if cell else "" for cell in row)
                        if row_text.strip():
                            all_text_parts.append(row_text)

            full_text = "\n".join(all_text_parts)

            if not full_text.strip():
                raise ValueError(
                    "No text could be extracted from the PDF. "
                    "The file might be image-based (scanned). "
                    "OCR support is not yet implemented."
                )

            logger.info(f"Successfully extracted text from {page_count} pages ({len(full_text)} chars).")

            return {
                "text": full_text,
                "page_count": page_count,
            }

    except pdfplumber.pdfminer.pdfparser.PDFSyntaxError as e:
        raise ValueError(f"Invalid or corrupted PDF file: {e}")
    except Exception as e:
        if isinstance(e, ValueError):
            raise
        raise ValueError(f"Failed to process PDF: {e}")
