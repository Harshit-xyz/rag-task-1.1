# RAG Question Paper Generator

An AI-powered backend that ingests academic documents, processes them through a RAG pipeline, and generates structured question papers. Built with FastAPI.

## Walkthrough

- **Project Setup**: Initialized a new Python project and set up a virtual environment.
- **FastAPI Application**: Created the main entry point `main.py` which mounts the API routers and configures CORS middleware.
- **API Endpoints**: 
  - Added a health check endpoint at `/` and `/health`.
  - Implemented the `sources` router for handling document uploads and ingestion.
- **Document Processing**: Included functionality to upload documents (PDF/DOCX) which will be processed for the RAG pipeline.
- **Testing**: Added `test_upload.py` to verify the document upload functionality works correctly.

## Implementation Plan

### Goal
To build the backend for a RAG-Powered Question Paper Generator that can accept academic documents, process them, and output a structured question paper.

### Proposed Changes
1. **Core Application Setup**
   - Create `main.py` using FastAPI.
   - Configure basic logging and CORS.
   - Add simple health check endpoints.

2. **API Structure**
   - Create an `app` directory structure with `api`, `models`, and `services`.
   - Implement the `sources` API endpoint to handle file uploads.

3. **RAG Pipeline (Next Steps)**
   - Integrate vector database for document embeddings.
   - Implement language model prompts to generate questions based on retrieved context.
   - Output structured JSON or PDF question papers.

### Verification Plan
- Run `uvicorn main:app --reload` to start the server.
- Verify that the `/docs` endpoint is accessible.
- Use `test_upload.py` or the Swagger UI to test document uploads.
