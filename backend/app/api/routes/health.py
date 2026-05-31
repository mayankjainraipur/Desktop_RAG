"""
Health Check Endpoint

Provides system health status including backend, Ollama, and ChromaDB connectivity.
"""

import logging
from typing import Dict, Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.core.config import get_settings
from app.services.ollama import get_ollama_service
from app.services.vector_store import get_vector_store


logger = logging.getLogger(__name__)
router = APIRouter()


class HealthResponse(BaseModel):
    """Health check response model."""
    status: str
    backend: str
    ollama: Dict[str, Any]
    chroma: Dict[str, Any]


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    Check system health status.
    
    Returns:
        HealthResponse with status of all components
        
    Validates:
    - Backend is running
    - Ollama is accessible and models are available
    - ChromaDB is accessible
    """
    settings = get_settings()
    
    # Check Ollama connectivity
    ollama_status = {"connected": False, "models": []}
    try:
        ollama_service = get_ollama_service()
        models = await ollama_service.list_models()
        ollama_status = {
            "connected": True,
            "models": models,
            "embedding_model": settings.ollama_embedding_model,
            "chat_model": settings.ollama_chat_model
        }
    except Exception as e:
        logger.error(f"Ollama health check failed: {e}")
        ollama_status = {
            "connected": False,
            "error": str(e)
        }
    
    # Check ChromaDB connectivity
    chroma_status = {"connected": False}
    try:
        vector_store = get_vector_store()
        collection_info = await vector_store.get_collection_info()
        chroma_status = {
            "connected": True,
            "collection": settings.chroma_collection_name,
            "document_count": collection_info.get("count", 0)
        }
    except Exception as e:
        logger.error(f"ChromaDB health check failed: {e}")
        chroma_status = {
            "connected": False,
            "error": str(e)
        }
    
    # Determine overall status
    overall_status = "healthy"
    if not ollama_status["connected"] or not chroma_status["connected"]:
        overall_status = "degraded"
    
    return HealthResponse(
        status=overall_status,
        backend="running",
        ollama=ollama_status,
        chroma=chroma_status
    )
