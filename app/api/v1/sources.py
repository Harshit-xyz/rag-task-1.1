"""
Sources API Router — v1

Handles document upload, text extraction, and cleaning.
"""

import logging

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.models.schemas import UploadResponse
from app.services.pdf_parser import extract_text_from_pdf
from app.services.docx_parser import extract_text_from_docx
from app.services.text_cleaner import clean_text

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/sources", tags=["Sources"])

# Allowed MIME types
ALLOWED_TYPES = {
    "application/pdf": "pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "docx",
}

# Max file size: 50 MB
MAX_FILE_SIZE_BYTES = 50 * 1024 * 1024  # 52,428,800 bytes


# TODO: Add auth dependency — Depends(get_current_user)
@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """
    Upload a PDF or DOCX document for text extraction.

    - Validates file type (PDF/DOCX only) and size (≤50MB).
    - Extracts raw text from the document.
    - Cleans the text (strips page numbers, headers, excess whitespace).
    - Logs the full cleaned text to console.
    - Returns metadata + a text preview (first 500 chars).
    """

    # --- 1. Validate file type ---
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Invalid file type: '{file.content_type}'. "
                f"Only PDF (.pdf) and Word Document (.docx) files are supported."
            ),
        )

    file_type = ALLOWED_TYPES[file.content_type]

    # --- 2. Read and validate file size ---
    file_bytes = await file.read()
    file_size_bytes = len(file_bytes)

    if file_size_bytes == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    if file_size_bytes > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=413,
            detail=(
                f"File too large: {file_size_bytes / (1024 * 1024):.1f}MB. "
                f"Maximum allowed size is {MAX_FILE_SIZE_BYTES / (1024 * 1024):.0f}MB."
            ),
        )

    file_size_mb = round(file_size_bytes / (1024 * 1024), 2)

    logger.info(f"Received file: '{file.filename}' ({file_type.upper()}, {file_size_mb}MB)")

    # --- 3. Extract raw text ---
    try:
        if file_type == "pdf":
            result = extract_text_from_pdf(file_bytes)
        else:
            result = extract_text_from_docx(file_bytes)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    except Exception as e:
        logger.exception(f"Unexpected error processing {file.filename}")
        raise HTTPException(status_code=500, detail=f"Failed to process document: {e}")

    raw_text = result["text"]
    page_count = result["page_count"]

    logger.info(f"Raw extraction complete: {page_count} pages, {len(raw_text)} chars")

    # --- 4. Clean text ---
    cleaned_text = clean_text(raw_text)

    # --- 5. Log the full cleaned text to console ---
    logger.info("=" * 80)
    logger.info(f"CLEANED TEXT OUTPUT for '{file.filename}':")
    logger.info("=" * 80)
    # Print in chunks to avoid log truncation
    chunk_size = 2000
    for i in range(0, len(cleaned_text), chunk_size):
        print(cleaned_text[i:i + chunk_size])
    logger.info("=" * 80)
    logger.info(f"END OF CLEANED TEXT ({len(cleaned_text)} total characters)")
    logger.info("=" * 80)

    # --- 6. Build response ---
    text_preview = cleaned_text[:500] + ("..." if len(cleaned_text) > 500 else "")

    return UploadResponse(
        filename=file.filename,
        file_size_mb=file_size_mb,
        content_type=file.content_type,
        pages_extracted=page_count,
        char_count=len(cleaned_text),
        text_preview=text_preview,
        message="Document uploaded and text extracted successfully.",
    )
