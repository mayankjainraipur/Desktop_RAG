"""
FastAPI Backend Entry Point for LocalRAG Desktop

This module initializes and runs the FastAPI application with all required
middleware, routers, and lifecycle management.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import health, folders, chat, conversations, settings, sources
from app.core.config import get_settings
from app.core.logging_config import setup_logging
from app.services.database import init_db
from app.services.vector_store import get_vector_store
from app.services.indexing_queue import get_indexing_queue


# Setup logging
setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager for startup and shutdown events.
    
    Handles:
    - Database initialization
    - Vector store initialization
    - Indexing queue startup
    - Graceful shutdown
    """
    settings = get_settings()
    logger.info("Starting LocalRAG Backend...")
    
    # Initialize database
    logger.info("Initializing database...")
    await init_db()
    
    # Initialize vector store
    logger.info("Initializing vector store...")
    vector_store = get_vector_store()
    await vector_store.initialize()
    
    # Start indexing queue
    logger.info("Starting indexing queue...")
    queue = get_indexing_queue()
    await queue.start()
    
    logger.info(f"Backend started successfully on port {settings.port}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down LocalRAG Backend...")
    await queue.stop()
    logger.info("Backend shutdown complete")


# Create FastAPI application
app = FastAPI(
    title="LocalRAG Desktop API",
    description="Privacy-first RAG API for local document chat",
    version="0.1.0",
    lifespan=lifespan
)

# Configure CORS for Tauri frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:1420", "tauri://localhost"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(health.router, prefix="/api", tags=["health"])
app.include_router(folders.router, prefix="/api/folders", tags=["folders"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(conversations.router, prefix="/api/conversations", tags=["conversations"])
app.include_router(settings.router, prefix="/api/settings", tags=["settings"])
app.include_router(sources.router, prefix="/api/sources", tags=["sources"])


if __name__ == "__main__":
    import uvicorn
    
    settings = get_settings()
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info"
    )
