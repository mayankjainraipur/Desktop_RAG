"""
Source Document Endpoints

Handles retrieval of source document chunks and metadata.
"""

import logging

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from app.services.source_service import get_source_service, SourceDetail


logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/{chunk_id}", response_model=SourceDetail)
async def get_source(chunk_id: str) -> SourceDetail:
    """
    Get detailed information about a source chunk.
    
    Args:
        chunk_id: Chunk ID to retrieve
        
    Returns:
        Source chunk with full metadata
        
    Raises:
        HTTPException: If chunk not found
    """
    source_service = get_source_service()
    try:
        return await source_service.get_source(chunk_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
