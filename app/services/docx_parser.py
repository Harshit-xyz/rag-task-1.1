"""
DOCX Text Extraction Service

Uses python-docx to extract raw text from Word documents.
Extracts text from both paragraphs and table cells to ensure
no content is missed.
"""

import io
import logging

from docx import Document

logger = logging.getLogger(__name__)


def extract_text_from_docx(file_bytes: bytes) -> dict:
    """
    Extract raw text from a DOCX file.

    Args:
        file_bytes: The raw bytes of the DOCX file.

    Returns:
        dict with keys:
            - text (str): The extracted raw text.
            - page_count (int): Estimated page count (DOCX doesn't have true pages,
              so we estimate based on ~3000 chars per page).

    Raises:
        ValueError: If the DOCX cannot be opened or contains no text.
    """
    try:
        doc = Document(io.BytesIO(file_bytes))
    except Exception as e:
        raise ValueError(f"Invalid or corrupted DOCX file: {e}")

    all_text_parts = []

    # --- Extract text from paragraphs ---
    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            all_text_parts.append(text)

    # --- Extract text from tables ---
    for table in doc.tables:
        for row in table.rows:
            row_cells = []
            for cell in row.cells:
                cell_text = cell.text.strip()
                if cell_text:
                    row_cells.append(cell_text)
            if row_cells:
                all_text_parts.append(" | ".join(row_cells))

    full_text = "\n".join(all_text_parts)

    if not full_text.strip():
        raise ValueError("No text could be extracted from the DOCX file. The document appears to be empty.")

    # Estimate page count (~3000 characters per A4 page is a reasonable estimate)
    estimated_pages = max(1, len(full_text) // 3000 + (1 if len(full_text) % 3000 else 0))

    logger.info(
        f"Successfully extracted text from DOCX: "
        f"{len(doc.paragraphs)} paragraphs, {len(doc.tables)} tables, "
        f"{len(full_text)} chars, ~{estimated_pages} estimated pages."
    )

    return {
        "text": full_text,
        "page_count": estimated_pages,
    }
