"""
Folder data models.
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class FolderCreate(BaseModel):
    """Model for creating a new folder."""
    path: str = Field(..., description="Absolute folder path")
    auto_watch: bool = Field(default=False, description="Enable automatic file watching")


class Folder(BaseModel):
    """Folder model with metadata."""
    id: str
    path: str
    name: str
    auto_watch: bool
    created_at: datetime
    last_indexed_at: Optional[datetime] = None
    document_count: int = 0
    status: str = "idle"  # idle, indexing, error
    
    model_config = {"from_attributes": True}
