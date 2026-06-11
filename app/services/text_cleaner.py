"""
Text Cleaning Pipeline

A multi-step pipeline to clean raw extracted text by removing
formatting artifacts commonly found in academic PDFs and DOCX files:
- Page numbers (various formats)
- Repeated headers/footers
- Excess whitespace and blank lines
- Non-printable control characters
"""

import re
import logging
from collections import Counter

logger = logging.getLogger(__name__)


def clean_text(raw_text: str) -> str:
    """
    Run the full text cleaning pipeline.

    Args:
        raw_text: The raw text extracted from a document.

    Returns:
        Cleaned text with formatting artifacts removed.
    """
    if not raw_text or not raw_text.strip():
        return ""

    text = raw_text

    # Step 1: Remove non-printable control characters (keep newlines, tabs, spaces)
    text = _strip_control_characters(text)

    # Step 2: Remove page numbers
    text = _strip_page_numbers(text)

    # Step 3: Remove repeated headers/footers
    text = _strip_repeated_headers_footers(text)

    # Step 4: Normalize whitespace
    text = _normalize_whitespace(text)

    # Step 5: Trim each line
    text = _trim_lines(text)

    # Step 6: Remove excessive blank lines (collapse 3+ newlines to 2)
    text = _collapse_blank_lines(text)

    # Step 7: Strip leading/trailing whitespace from entire text
    text = text.strip()

    chars_removed = len(raw_text) - len(text)
    logger.info(
        f"Text cleaning complete: {len(raw_text)} -> {len(text)} chars "
        f"({chars_removed} chars removed, {chars_removed / max(len(raw_text), 1) * 100:.1f}% reduction)"
    )

    return text


def _strip_control_characters(text: str) -> str:
    """Remove non-printable characters except newlines, carriage returns, and tabs."""
    # Keep: \n (10), \r (13), \t (9), and all printable chars (32+)
    return re.sub(r'[^\x09\x0A\x0D\x20-\x7E\u00A0-\uFFFF]', '', text)


def _strip_page_numbers(text: str) -> str:
    """
    Remove common page number patterns:
    - "Page 1 of 10", "Page 1/10"
    - "- 1 -", "— 1 —"
    - Standalone numbers on their own line (likely page numbers)
    - "1 | Page", "Page | 1"
    """
    # "Page X of Y" or "Page X / Y"
    text = re.sub(r'(?im)^[\s]*page\s+\d+\s*(of|/)\s*\d+[\s]*$', '', text)

    # "Page X" at start or end of line
    text = re.sub(r'(?im)^[\s]*page\s+\d+[\s]*$', '', text)

    # "- 1 -" or "— 1 —" style
    text = re.sub(r'(?m)^[\s]*[-—]\s*\d+\s*[-—][\s]*$', '', text)

    # "X | Page" or "Page | X"
    text = re.sub(r'(?im)^[\s]*\d+\s*\|\s*page[\s]*$', '', text)
    text = re.sub(r'(?im)^[\s]*page\s*\|\s*\d+[\s]*$', '', text)

    # Standalone numbers on their own line (1-4 digits, likely page numbers)
    text = re.sub(r'(?m)^[\s]*\d{1,4}[\s]*$', '', text)

    return text


def _strip_repeated_headers_footers(text: str) -> str:
    """
    Detect and remove lines that appear repeatedly throughout the document.
    These are typically headers or footers that get extracted on every page.

    Strategy: Split text into chunks (~page-sized), find lines that appear
    in more than 50% of chunks — those are likely headers/footers.
    """
    lines = text.split('\n')

    if len(lines) < 20:
        # Too short to have meaningful repeated headers
        return text

    # Split into approximate page chunks (~40 lines each)
    chunk_size = 40
    chunks = [lines[i:i + chunk_size] for i in range(0, len(lines), chunk_size)]

    if len(chunks) < 3:
        # Need at least 3 chunks to detect patterns
        return text

    # Count how many chunks each non-empty line appears in
    line_chunk_count = Counter()
    for chunk in chunks:
        # Use a set to count each line only once per chunk
        unique_lines_in_chunk = set()
        for line in chunk:
            stripped = line.strip()
            if stripped and len(stripped) > 3:  # Ignore very short lines
                unique_lines_in_chunk.add(stripped)
        for line in unique_lines_in_chunk:
            line_chunk_count[line] += 1

    # Lines appearing in > 50% of chunks are likely headers/footers
    threshold = len(chunks) * 0.5
    repeated_lines = {line for line, count in line_chunk_count.items() if count > threshold}

    if repeated_lines:
        logger.info(f"Detected {len(repeated_lines)} repeated header/footer lines to remove.")
        lines = [line for line in lines if line.strip() not in repeated_lines]

    return '\n'.join(lines)


def _normalize_whitespace(text: str) -> str:
    """Collapse multiple spaces/tabs to a single space (per line)."""
    # Replace tabs with spaces
    text = text.replace('\t', ' ')
    # Collapse multiple spaces to one
    text = re.sub(r' {2,}', ' ', text)
    return text


def _trim_lines(text: str) -> str:
    """Strip leading and trailing whitespace from each line."""
    lines = text.split('\n')
    lines = [line.strip() for line in lines]
    return '\n'.join(lines)


def _collapse_blank_lines(text: str) -> str:
    """Collapse 3 or more consecutive newlines to just 2 (one blank line)."""
    return re.sub(r'\n{3,}', '\n\n', text)
