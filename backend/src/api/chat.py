"""Chat API Router

This module provides the chat endpoint for AI-powered task management.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from uuid import UUID

from ..database.database import get_session
from ..middleware.auth_middleware import get_current_user
from ..agent.orchestrator import process_chat_message

router = APIRouter()


class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    message: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Response model for chat endpoint"""
    conversation_id: str
    response: str
    tool_calls: Optional[List[Dict[str, Any]]] = None


@router.post("/{user_id}/chat", response_model=ChatResponse)
async def chat(
    user_id: str,
    chat_request: ChatRequest,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Process a chat message for the authenticated user.

    Args:
        user_id: User ID from path parameter
        chat_request: Chat request with message and optional conversation_id
        current_user: Authenticated user from JWT token
        session: Database session

    Returns:
        ChatResponse with conversation_id, response, and tool_calls

    Raises:
        HTTPException: 400 for invalid user_id format
        HTTPException: 403 if user_id doesn't match authenticated user
        HTTPException: 500 for server errors
    """
    try:
        # Validate user_id format
        try:
            user_uuid = UUID(user_id)
        except (ValueError, AttributeError):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid user_id format: must be a valid UUID"
            )

        # Validate that path user_id matches authenticated user
        authenticated_user_id = UUID(current_user["user_id"])
        if user_uuid != authenticated_user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User ID in path does not match authenticated user"
            )

        # Parse optional conversation_id
        conversation_uuid = None
        if chat_request.conversation_id:
            try:
                conversation_uuid = UUID(chat_request.conversation_id)
            except (ValueError, AttributeError):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid conversation_id format: must be a valid UUID"
                )

        # Process chat message through agent
        result = await process_chat_message(
            db=session,
            user_id=user_uuid,
            message=chat_request.message,
            conversation_id=conversation_uuid
        )

        # Check if result is an error response
        if isinstance(result, dict) and result.get("success") is False:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result.get("error", "Failed to process chat message")
            )

        return ChatResponse(
            conversation_id=result["conversation_id"],
            response=result["response"],
            tool_calls=result.get("tool_calls")
        )

    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while processing chat message: {str(e)}"
        )
