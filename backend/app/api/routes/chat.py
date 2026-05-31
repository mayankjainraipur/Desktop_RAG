"""
Chat Endpoint

Handles RAG query processing with streaming responses.
"""

import logging
from typing import AsyncGenerator

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.services.rag_service import get_rag_service


logger = logging.getLogger(__name__)
router = APIRouter()


class ChatRequest(BaseModel):
    """Chat request model."""
    conversation_id: str
    message: str
    top_k: int = 5


@router.post("")
async def chat(request: ChatRequest) -> StreamingResponse:
    """
    Process a chat query with streaming response.
    
    Args:
        request: Chat request with conversation ID and message
        
    Returns:
        Streaming response with tokens and sources
        
    Raises:
        HTTPException: If conversation not found or processing fails
    """
    rag_service = get_rag_service()
    
    try:
        async def generate() -> AsyncGenerator[str, None]:
            """Generate streaming response."""
            async for chunk in rag_service.process_query(
                conversation_id=request.conversation_id,
                query=request.message,
                top_k=request.top_k
            ):
                yield chunk.model_dump_json() + "\n"
        
        return StreamingResponse(
            generate(),
            media_type="application/x-ndjson"
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Chat processing failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process chat request"
        )
