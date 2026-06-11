"""
RAG-Powered Question Paper Generator — Main Application Entry Point

Starts the FastAPI server with CORS middleware and mounts all API routers.
"""

import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

import logging
# pyrefly: ignore [missing-import]
import uvicorn
# pyrefly: ignore [missing-import]
from fastapi import FastAPI
# pyrefly: ignore [missing-import]
from fastapi.middleware.cors import CORSMiddleware
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv

from app.api.v1.sources import router as sources_router

# Load environment variables
load_dotenv()

# --- Configure Logging ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

# --- Create FastAPI App ---
app = FastAPI(
    title="RAG Question Paper Generator",
    description=(
        "An AI-powered backend that ingests academic documents, "
        "processes them through a RAG pipeline, and generates "
        "structured question papers."
    ),
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# --- CORS Middleware ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Mount Routers ---
app.include_router(sources_router, prefix="/api/v1")


# --- Health Check ---
@app.get("/", tags=["Health"])
async def root():
    return {
        "service": "RAG Question Paper Generator",
        "version": "0.1.0",
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy"}


# --- Run Server ---
if __name__ == "__main__":
    logger.info("Starting RAG Question Paper Generator server...")
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
