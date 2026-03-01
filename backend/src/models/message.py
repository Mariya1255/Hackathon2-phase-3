from sqlmodel import SQLModel, Field, Relationship, Column, JSON
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional, List, Dict, Any, TYPE_CHECKING
import enum

if TYPE_CHECKING:
    from .conversation import Conversation

class MessageRole(str, enum.Enum):
    USER = "user"
    ASSISTANT = "assistant"

class Message(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    conversation_id: UUID = Field(foreign_key="conversation.id", index=True)
    role: MessageRole = Field(nullable=False)
    content: str = Field(nullable=False)
    tool_calls: Optional[List[Dict[str, Any]]] = Field(default=None, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationship
    conversation: "Conversation" = Relationship(back_populates="messages")
