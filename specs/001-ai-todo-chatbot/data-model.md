# Data Model: AI Todo Chatbot (Incremental)

**Feature**: 001-ai-todo-chatbot | **Date**: 2026-02-28

## Existing Models (Keep As-Is)

### Users Table ✓ EXISTING
- id (UUID, PK)
- email (VARCHAR(255), UNIQUE)
- password (VARCHAR(255), hashed)
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)

**Status**: Already implemented, no changes needed

### Tasks Table ✓ EXISTING → MODIFY
**Current Schema**:
- id (UUID, PK)
- user_id (UUID, FK → users.id)
- title (VARCHAR(255))
- description (VARCHAR(1000), nullable)
- status (ENUM: pending, in_progress, completed)
- created_at (TIMESTAMP)
- updated_at (TIMESTAMP)

**Required Changes**:
- ADD due_date (TIMESTAMP, nullable)
- ADD priority (ENUM: low, medium, high, nullable)
- MODIFY status ENUM to (pending, complete) - align with spec

**Migration Required**: Yes

## New Models (To Be Created)

### Conversations Table ✗ NEW

**Purpose**: Store chat sessions between user and AI

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY | Unique conversation identifier |
| user_id | UUID | FOREIGN KEY → user.id, NOT NULL | Conversation owner |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Conversation start time |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Last message time |

**Indexes**:
- PRIMARY KEY on id
- INDEX on (user_id, updated_at DESC) for recent conversations

**Validation Rules**:
- user_id must reference existing user

---

### Messages Table ✗ NEW

**Purpose**: Store individual messages within conversations

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY | Unique message identifier |
| conversation_id | UUID | FOREIGN KEY → conversation.id, NOT NULL | Parent conversation |
| role | ENUM('user', 'assistant') | NOT NULL | Message sender |
| content | TEXT | NOT NULL | Message text |
| tool_calls | JSONB | NULL | MCP tool execution details |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Message timestamp |

**Indexes**:
- PRIMARY KEY on id
- INDEX on (conversation_id, created_at) for message ordering

**Validation Rules**:
- role must be 'user' or 'assistant'
- content must not be empty
- tool_calls must be valid JSON array or NULL
- conversation_id must reference existing conversation

**tool_calls JSON Structure**:
```json
[
  {
    "tool": "add_task",
    "input": {"user_id": "...", "title": "..."},
    "output": {"task_id": "...", "message": "Task created"}
  }
]
```

## Entity Relationship Diagram

```
User (1) ──< (N) Task [EXISTING]
User (1) ──< (N) Conversation [NEW]
Conversation (1) ──< (N) Message [NEW]
```

**Purpose**: Store chat sessions between user and AI

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY | Unique conversation identifier |
| user_id | UUID | FOREIGN KEY → users.id, NOT NULL | Conversation owner |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Conversation start time |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Last message time |

**Indexes**:
- PRIMARY KEY on id
- INDEX on (user_id, updated_at DESC) for recent conversations

**Validation Rules**:
- user_id must reference existing user

---

### Messages

**Purpose**: Store individual messages within conversations

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | UUID | PRIMARY KEY | Unique message identifier |
| conversation_id | UUID | FOREIGN KEY → conversations.id, NOT NULL | Parent conversation |
| role | ENUM('user', 'assistant') | NOT NULL | Message sender |
| content | TEXT | NOT NULL | Message text |
| tool_calls | JSONB | NULL | MCP tool execution details |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Message timestamp |

**Indexes**:
- PRIMARY KEY on id
- INDEX on (conversation_id, created_at) for message ordering
- GIN INDEX on tool_calls for JSON queries (optional)

**Validation Rules**:
- role must be 'user' or 'assistant'
- content must not be empty
- tool_calls must be valid JSON array or NULL
- conversation_id must reference existing conversation

**tool_calls JSON Structure**:
```json
[
  {
    "tool": "add_task",
    "input": {"user_id": "...", "title": "..."},
    "output": {"task_id": "...", "message": "Task created"}
  }
]
```

---

## SQLModel Definitions

### User Model
```python
from sqlmodel import SQLModel, Field
from datetime import datetime
from uuid import UUID, uuid4

class User(SQLModel, table=True):
    __tablename__ = "users"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    email: str = Field(unique=True, index=True, max_length=255)
    password_hash: str = Field(max_length=255)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

### Task Model
```python
from enum import Enum

class TaskStatus(str, Enum):
    PENDING = "pending"
    COMPLETE = "complete"

class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class Task(SQLModel, table=True):
    __tablename__ = "tasks"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True)
    title: str = Field(max_length=200)
    description: str | None = None
    status: TaskStatus = Field(default=TaskStatus.PENDING)
    priority: TaskPriority | None = None
    due_date: datetime | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

### Conversation Model
```python
class Conversation(SQLModel, table=True):
    __tablename__ = "conversations"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="users.id", index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

### Message Model
```python
from typing import List, Dict, Any

class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"

class Message(SQLModel, table=True):
    __tablename__ = "messages"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    conversation_id: UUID = Field(foreign_key="conversations.id", index=True)
    role: MessageRole
    content: str
    tool_calls: List[Dict[str, Any]] | None = Field(default=None, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

## Migration Script (Alembic)

### Migration: Add Chat Support

```python
# alembic/versions/YYYYMMDD_add_chat_support.py

def upgrade():
    # 1. Modify tasks table
    op.add_column('task', sa.Column('due_date', sa.TIMESTAMP(), nullable=True))
    op.add_column('task', sa.Column('priority', sa.Enum('low', 'medium', 'high', name='taskpriority'), nullable=True))

    # Update status enum if needed (from in_progress to just pending/complete)
    # Note: May require data migration for existing in_progress tasks

    # 2. Create conversations table
    op.create_table(
        'conversation',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(), nullable=False),
        sa.Column('updated_at', sa.TIMESTAMP(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'])
    )
    op.create_index('ix_conversation_user_updated', 'conversation', ['user_id', 'updated_at'])

    # 3. Create messages table
    op.create_table(
        'message',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('conversation_id', sa.UUID(), nullable=False),
        sa.Column('role', sa.Enum('user', 'assistant', name='messagerole'), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('tool_calls', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversation.id'])
    )
    op.create_index('ix_message_conversation_created', 'message', ['conversation_id', 'created_at'])

def downgrade():
    op.drop_table('message')
    op.drop_table('conversation')
    op.drop_column('task', 'priority')
    op.drop_column('task', 'due_date')
```

## Updated SQLModel Definitions

### Task Model (Modified)

```python
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from uuid import UUID, uuid4
from typing import Optional
import enum

class TaskStatus(str, enum.Enum):
    PENDING = "pending"
    COMPLETE = "complete"  # Changed from COMPLETED

class TaskPriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class Task(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="user.id", index=True)
    title: str = Field(max_length=255)  # Changed from 200 to match existing
    description: Optional[str] = Field(default=None, max_length=1000)
    status: TaskStatus = Field(default=TaskStatus.PENDING)
    priority: Optional[TaskPriority] = None  # NEW
    due_date: Optional[datetime] = None  # NEW
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    user: "User" = Relationship(back_populates="tasks")
```

### Conversation Model (New)

```python
class Conversation(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    user_id: UUID = Field(foreign_key="user.id", index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    user: "User" = Relationship(back_populates="conversations")
    messages: List["Message"] = Relationship(back_populates="conversation")
```

### Message Model (New)

```python
from typing import List, Dict, Any

class MessageRole(str, enum.Enum):
    USER = "user"
    ASSISTANT = "assistant"

class Message(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    conversation_id: UUID = Field(foreign_key="conversation.id", index=True)
    role: MessageRole
    content: str
    tool_calls: Optional[List[Dict[str, Any]]] = Field(default=None, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)

    conversation: "Conversation" = Relationship(back_populates="messages")
```

### User Model (Update Relationships)

```python
class User(SQLModel, table=True):
    # ... existing fields ...

    tasks: List["Task"] = Relationship(back_populates="user")
    conversations: List["Conversation"] = Relationship(back_populates="user")  # NEW
```

## Query Patterns

### Get User Tasks
```python
def get_user_tasks(session: Session, user_id: UUID, status: TaskStatus = None):
    query = select(Task).where(Task.user_id == user_id)
    if status:
        query = query.where(Task.status == status)
    return session.exec(query.order_by(Task.created_at.desc())).all()
```

### Get Conversation History
```python
def get_conversation_messages(session: Session, conversation_id: UUID, limit: int = 50):
    query = select(Message).where(
        Message.conversation_id == conversation_id
    ).order_by(Message.created_at).limit(limit)
    return session.exec(query).all()
```

### Create Task
```python
def create_task(session: Session, user_id: UUID, title: str, **kwargs):
    task = Task(user_id=user_id, title=title, **kwargs)
    session.add(task)
    session.commit()
    session.refresh(task)
    return task
```

## Data Integrity Rules

1. **Cascade Deletes**: When user deleted, cascade delete tasks, conversations, and messages
2. **Soft Deletes**: Consider soft delete for tasks (add deleted_at column) for audit trail
3. **Timestamps**: Auto-update updated_at on record modification
4. **User Isolation**: All queries must filter by user_id from authenticated session
5. **Transaction Boundaries**: Wrap multi-table operations in transactions
