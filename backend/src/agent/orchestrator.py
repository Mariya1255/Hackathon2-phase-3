"""Agent Orchestrator for AI Todo Chatbot

This module handles the OpenAI agent orchestration, including:
- OpenAI client configuration
- Conversation history management
- MCP tool registration
- Agent response generation
"""

import os
import logging
from typing import List, Dict, Any, Optional
from uuid import UUID
from datetime import datetime

from openai import OpenAI
from sqlalchemy.orm import Session

from src.models.conversation import Conversation
from src.models.message import Message, MessageRole
from src.mcp.server import mcp_server, create_error_response

logger = logging.getLogger(__name__)

# Initialize OpenAI client with API key from environment
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Default model for agent
DEFAULT_MODEL = "gpt-4"


async def load_conversation_history(
    db: Session,
    conversation_id: UUID
) -> List[Dict[str, Any]]:
    """Load conversation history from database.

    Args:
        db: Database session
        conversation_id: Conversation UUID

    Returns:
        List of message dictionaries in OpenAI format
    """
    try:
        messages = db.query(Message).filter(
            Message.conversation_id == conversation_id
        ).order_by(Message.created_at.asc()).all()

        history = []
        for msg in messages:
            message_dict = {
                "role": msg.role.value,
                "content": msg.content
            }
            if msg.tool_calls:
                message_dict["tool_calls"] = msg.tool_calls
            history.append(message_dict)

        return history

    except Exception as e:
        logger.error(f"Error loading conversation history: {e}")
        return []


async def get_or_create_conversation(
    db: Session,
    user_id: UUID,
    conversation_id: Optional[UUID] = None
) -> Conversation:
    """Get existing conversation or create new one.

    Args:
        db: Database session
        user_id: User UUID
        conversation_id: Optional existing conversation UUID

    Returns:
        Conversation object
    """
    if conversation_id:
        conversation = db.query(Conversation).filter(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id
        ).first()
        if conversation:
            return conversation

    # Create new conversation
    conversation = Conversation(
        user_id=user_id,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation


async def save_message(
    db: Session,
    conversation_id: UUID,
    role: MessageRole,
    content: str,
    tool_calls: Optional[List[Dict[str, Any]]] = None
) -> Message:
    """Save a message to the database.

    Args:
        db: Database session
        conversation_id: Conversation UUID
        role: Message role (user or assistant)
        content: Message content
        tool_calls: Optional tool calls made by assistant

    Returns:
        Created Message object
    """
    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content,
        tool_calls=tool_calls,
        created_at=datetime.utcnow()
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    return message


async def process_chat_message(
    db: Session,
    user_id: UUID,
    message: str,
    conversation_id: Optional[UUID] = None
) -> Dict[str, Any]:
    """Process a chat message through the AI agent.

    Args:
        db: Database session
        user_id: User UUID
        message: User's message
        conversation_id: Optional existing conversation UUID

    Returns:
        Response dictionary with conversation_id, response, and tool_calls
    """
    try:
        # Get or create conversation
        conversation = await get_or_create_conversation(db, user_id, conversation_id)

        # Load conversation history
        history = await load_conversation_history(db, conversation.id)

        # Add user message to history
        history.append({
            "role": "user",
            "content": message
        })

        # Save user message to database
        await save_message(db, conversation.id, MessageRole.USER, message)

        # Get MCP tool definitions
        tools = mcp_server.list_tools()

        # System prompt for task management agent
        system_message = {
            "role": "system",
            "content": (
                "You are a helpful task management assistant. "
                "You help users manage their tasks through natural language. "
                "You can add, list, complete, delete, and update tasks. "
                "Always confirm actions and provide clear feedback. "
                "When users ask to add tasks, extract the title, due date, and priority from their message. "
                "Be conversational and friendly."
            )
        }

        # Call OpenAI agent with tools
        response = client.chat.completions.create(
            model=DEFAULT_MODEL,
            messages=[system_message] + history,
            tools=tools if tools else None
        )

        # Extract response
        assistant_message = response.choices[0].message
        response_content = assistant_message.content or ""
        tool_calls = None

        if assistant_message.tool_calls:
            tool_calls = [
                {
                    "id": tc.id,
                    "type": tc.type,
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments
                    }
                }
                for tc in assistant_message.tool_calls
            ]

        # Save assistant message to database
        await save_message(
            db,
            conversation.id,
            MessageRole.ASSISTANT,
            response_content,
            tool_calls
        )

        # Update conversation timestamp
        conversation.updated_at = datetime.utcnow()
        db.commit()

        return {
            "conversation_id": str(conversation.id),
            "response": response_content,
            "tool_calls": tool_calls
        }

    except Exception as e:
        logger.error(f"Error processing chat message: {e}")
        return create_error_response(
            "Failed to process message",
            str(e)
        )
