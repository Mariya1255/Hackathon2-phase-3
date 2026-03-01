from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional
import enum

# Enum for task status
class TaskStatus(str, enum.Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETE = "complete"  # Changed from COMPLETED

# Enum for task priority
class TaskPriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class TaskBase(SQLModel):
    title: str = Field(nullable=False, max_length=255)
    description: Optional[str] = Field(default=None, max_length=1000)
    status: TaskStatus = Field(default=TaskStatus.PENDING)
    priority: Optional[TaskPriority] = Field(default=None)  # NEW
    due_date: Optional[datetime] = Field(default=None)  # NEW
    user_id: UUID = Field(nullable=False, foreign_key="user.id")

class Task(TaskBase, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationship with User
    user: "User" = Relationship(back_populates="tasks")

class TaskCreate(TaskBase):
    title: str
    user_id: UUID

class TaskCreateRequest(SQLModel):
    """Schema for task creation request from frontend (without user_id)"""
    title: str = Field(min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=1000)
    status: Optional[TaskStatus] = Field(default=TaskStatus.PENDING)
    priority: Optional[TaskPriority] = Field(default=None)  # NEW
    due_date: Optional[datetime] = Field(default=None)  # NEW

class TaskUpdate(SQLModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None  # NEW
    due_date: Optional[datetime] = None  # NEW

class TaskResponse(TaskBase):
    id: UUID
    created_at: datetime
    updated_at: datetime