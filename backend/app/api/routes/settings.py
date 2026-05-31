"""
Settings Management Endpoints

Handles application settings retrieval and updates.
"""

import logging

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from app.services.settings_service import get_settings_service, AppSettings


logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("", response_model=AppSettings)
async def get_settings() -> AppSettings:
    """
    Get current application settings.
    
    Returns:
        Current settings configuration
    """
    settings_service = get_settings_service()
    return await settings_service.get_settings()


@router.post("", response_model=AppSettings)
async def update_settings(settings: AppSettings) -> AppSettings:
    """
    Update application settings.
    
    Args:
        settings: New settings configuration
        
    Returns:
        Updated settings
        
    Raises:
        HTTPException: If settings validation fails
    """
    settings_service = get_settings_service()
    try:
        return await settings_service.update_settings(settings)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
