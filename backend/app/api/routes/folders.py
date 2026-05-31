"""
Folder Management Endpoints

Handles folder addition, removal, listing, and reindexing operations.
"""

import logging
from typing import List

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from app.models.folder import Folder, FolderCreate
from app.services.folder_service import get_folder_service


logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("", response_model=List[Folder])
async def list_folders() -> List[Folder]:
    """
    Get all configured folders.
    
    Returns:
        List of folders with metadata and status
    """
    folder_service = get_folder_service()
    return await folder_service.list_folders()


@router.post("", response_model=Folder, status_code=status.HTTP_201_CREATED)
async def add_folder(folder_data: FolderCreate) -> Folder:
    """
    Add a new folder for indexing.
    
    Args:
        folder_data: Folder path and configuration
        
    Returns:
        Created folder with metadata
        
    Raises:
        HTTPException: If folder path is invalid or already exists
    """
    folder_service = get_folder_service()
    try:
        return await folder_service.add_folder(folder_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/{folder_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_folder(folder_id: str) -> None:
    """
    Remove a folder and all its indexed documents.
    
    Args:
        folder_id: Folder ID to remove
        
    Raises:
        HTTPException: If folder not found
    """
    folder_service = get_folder_service()
    try:
        await folder_service.remove_folder(folder_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.post("/{folder_id}/reindex", status_code=status.HTTP_202_ACCEPTED)
async def reindex_folder(folder_id: str) -> dict:
    """
    Trigger manual reindexing of a folder.
    
    Args:
        folder_id: Folder ID to reindex
        
    Returns:
        Job information
        
    Raises:
        HTTPException: If folder not found
    """
    folder_service = get_folder_service()
    try:
        job_id = await folder_service.reindex_folder(folder_id)
        return {"job_id": job_id, "status": "queued"}
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
