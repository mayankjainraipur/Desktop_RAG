"""
Ollama service for embeddings and chat.

Placeholder for Ollama integration - will be implemented in future tasks.
"""

import logging
from typing import List
from functools import lru_cache

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class OllamaService:
    """Service for interacting with Ollama API."""
    
    def __init__(self):
        self.settings = get_settings()
    
    async def list_models(self) -> List[str]:
        """List available models."""
        logger.info("Ollama list_models placeholder - to be implemented")
        return []


@lru_cache()
def get_ollama_service() -> OllamaService:
    """Get cached Ollama service instance."""
    return OllamaService()
