"""
Conversation and message data models.
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class Source(BaseModel):
    """Source citation model."""
    chunk_id: str
    document_id: str
    file_name: str
    file_path: str
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    relevance_score: float


class Message(BaseModel):
    """Message model."""
    id: str
    conversation_id: str
    role: str  # user, assistant
    content: str
    sources: List[Source] = Field(default_factory=list)
    timestamp: datetime
    
    model_config = {"from_attributes": True}


class ConversationCreate(BaseModel):
    """Model for creating a new conversation."""
    title: str = Field(..., description="Conversation title")


class Conversation(BaseModel):
    """Conversation model with metadata."""
    id: str
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int = 0
    
    model_config = {"from_attributes": True}


class ConversationDetail(Conversation):
    """Conversation with messages."""
    messages: List[Message] = Field(default_factory=list)
