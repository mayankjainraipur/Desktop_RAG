"""
Conversation Management Endpoints

Handles conversation creation, listing, retrieval, and deletion.
"""

import logging
from typing import List

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel

from app.models.conversation import Conversation, ConversationCreate, ConversationDetail
from app.services.conversation_service import get_conversation_service


logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("", response_model=List[Conversation])
async def list_conversations() -> List[Conversation]:
    """
    Get all conversations.
    
    Returns:
        List of conversations with metadata
    """
    conversation_service = get_conversation_service()
    return await conversation_service.list_conversations()


@router.post("", response_model=Conversation, status_code=status.HTTP_201_CREATED)
async def create_conversation(data: ConversationCreate) -> Conversation:
    """
    Create a new conversation.
    
    Args:
        data: Conversation title
        
    Returns:
        Created conversation
    """
    conversation_service = get_conversation_service()
    return await conversation_service.create_conversation(data)


@router.get("/{conversation_id}", response_model=ConversationDetail)
async def get_conversation(conversation_id: str) -> ConversationDetail:
    """
    Get conversation details with messages.
    
    Args:
        conversation_id: Conversation ID
        
    Returns:
        Conversation with all messages
        
    Raises:
        HTTPException: If conversation not found
    """
    conversation_service = get_conversation_service()
    try:
        return await conversation_service.get_conversation(conversation_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(conversation_id: str) -> None:
    """
    Delete a conversation and all its messages.
    
    Args:
        conversation_id: Conversation ID to delete
        
    Raises:
        HTTPException: If conversation not found
    """
    conversation_service = get_conversation_service()
    try:
        await conversation_service.delete_conversation(conversation_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
