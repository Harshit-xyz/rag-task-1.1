from pydantic import BaseModel


class UploadResponse(BaseModel):
    """Response model for the document upload endpoint."""

    filename: str
    file_size_mb: float
    content_type: str
    pages_extracted: int
    char_count: int
    text_preview: str  # First 500 characters of cleaned text
    message: str
