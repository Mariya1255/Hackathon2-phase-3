"""Add Task MCP Tool

This tool allows the AI agent to create tasks from natural language input.
It extracts title, due_date, and priority from user messages.
"""

import re
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from uuid import UUID

from sqlmodel import Session

from src.mcp.server import mcp_server, validate_user_id, create_success_response, create_error_response
from src.models.task import Task, TaskStatus, TaskPriority
from src.database.database import get_session


def parse_due_date(text: str) -> Optional[datetime]:
    """Parse due date from natural language text.

    Args:
        text: Natural language text containing date information

    Returns:
        datetime object or None if no date found

    Examples:
        "tomorrow" -> tomorrow's date
        "today" -> today's date
        "next week" -> 7 days from now
        "in 3 days" -> 3 days from now
    """
    text_lower = text.lower()
    now = datetime.utcnow()

    # Today
    if "today" in text_lower:
        return now.replace(hour=23, minute=59, second=59)

    # Tomorrow
    if "tomorrow" in text_lower:
        return (now + timedelta(days=1)).replace(hour=23, minute=59, second=59)

    # Next week
    if "next week" in text_lower:
        return (now + timedelta(days=7)).replace(hour=23, minute=59, second=59)

    # This week
    if "this week" in text_lower:
        days_until_sunday = 6 - now.weekday()
        return (now + timedelta(days=days_until_sunday)).replace(hour=23, minute=59, second=59)

    # In X days/weeks
    match = re.search(r'in (\d+) (day|days|week|weeks)', text_lower)
    if match:
        number = int(match.group(1))
        unit = match.group(2)
        if 'week' in unit:
            return (now + timedelta(weeks=number)).replace(hour=23, minute=59, second=59)
        else:
            return (now + timedelta(days=number)).replace(hour=23, minute=59, second=59)

    # Specific date patterns (YYYY-MM-DD, MM/DD/YYYY, etc.)
    date_patterns = [
        r'(\d{4})-(\d{2})-(\d{2})',  # YYYY-MM-DD
        r'(\d{1,2})/(\d{1,2})/(\d{4})',  # MM/DD/YYYY
    ]

    for pattern in date_patterns:
        match = re.search(pattern, text)
        if match:
            try:
                if '-' in pattern:
                    year, month, day = int(match.group(1)), int(match.group(2)), int(match.group(3))
                else:
                    month, day, year = int(match.group(1)), int(match.group(2)), int(match.group(3))
                return datetime(year, month, day, 23, 59, 59)
            except ValueError:
                continue

    return None


def parse_priority(text: str) -> Optional[TaskPriority]:
    """Parse priority from natural language text.

    Args:
        text: Natural language text containing priority information

    Returns:
        TaskPriority enum or None if no priority found

    Examples:
        "high priority" -> TaskPriority.HIGH
        "urgent" -> TaskPriority.HIGH
        "low priority" -> TaskPriority.LOW
    """
    text_lower = text.lower()

    # High priority keywords
    high_keywords = ['high priority', 'urgent', 'important', 'critical', 'asap']
    if any(keyword in text_lower for keyword in high_keywords):
        return TaskPriority.HIGH

    # Low priority keywords
    low_keywords = ['low priority', 'whenever', 'someday', 'not urgent']
    if any(keyword in text_lower for keyword in low_keywords):
        return TaskPriority.LOW

    # Medium priority keywords
    medium_keywords = ['medium priority', 'normal priority', 'moderate']
    if any(keyword in text_lower for keyword in medium_keywords):
        return TaskPriority.MEDIUM

    return None


def extract_title(text: str) -> str:
    """Extract task title from natural language text.

    Args:
        text: Natural language text

    Returns:
        Cleaned task title

    Examples:
        "Add a task to buy groceries tomorrow" -> "buy groceries"
        "Remind me to call mom" -> "call mom"
    """
    text_lower = text.lower()

    # Remove common prefixes
    prefixes = [
        'add a task to ',
        'add task to ',
        'create a task to ',
        'create task to ',
        'remind me to ',
        'i need to ',
        'todo: ',
        'task: '
    ]

    for prefix in prefixes:
        if text_lower.startswith(prefix):
            text = text[len(prefix):]
            break

    # Remove date and priority phrases
    date_phrases = [
        r'\s+tomorrow\b',
        r'\s+today\b',
        r'\s+next week\b',
        r'\s+this week\b',
        r'\s+in \d+ (day|days|week|weeks)\b',
        r'\s+\d{4}-\d{2}-\d{2}\b',
        r'\s+\d{1,2}/\d{1,2}/\d{4}\b'
    ]

    priority_phrases = [
        r'\s+high priority\b',
        r'\s+low priority\b',
        r'\s+medium priority\b',
        r'\s+urgent\b',
        r'\s+important\b',
        r'\s+critical\b',
        r'\s+asap\b'
    ]

    for pattern in date_phrases + priority_phrases:
        text = re.sub(pattern, '', text, flags=re.IGNORECASE)

    # Clean up and capitalize
    text = text.strip()
    if text:
        text = text[0].upper() + text[1:]

    return text


@mcp_server.tool()
async def add_task(
    user_id: str,
    title: str,
    description: Optional[str] = None,
    raw_message: Optional[str] = None
) -> Dict[str, Any]:
    """Add a new task for the user.

    This tool creates a task from natural language input. It can extract
    due dates and priorities from the message text.

    Args:
        user_id: User UUID string
        title: Task title (can be raw natural language)
        description: Optional task description
        raw_message: Optional full message for better parsing

    Returns:
        Success response with task details or error response

    Examples:
        add_task(user_id="...", title="Buy groceries tomorrow")
        add_task(user_id="...", title="Call mom", raw_message="Remind me to call mom today high priority")
    """
    try:
        # Validate user_id
        user_uuid = validate_user_id(user_id)

        # Use raw_message for parsing if available, otherwise use title
        parse_text = raw_message if raw_message else title

        # Extract clean title
        clean_title = extract_title(title)
        if not clean_title:
            return create_error_response("Could not extract task title from message")

        # Parse due_date and priority from text
        due_date = parse_due_date(parse_text)
        priority = parse_priority(parse_text)

        # Create task in database
        db: Session = next(get_session())
        try:
            task = Task(
                user_id=user_uuid,
                title=clean_title,
                description=description,
                status=TaskStatus.PENDING,
                due_date=due_date,
                priority=priority,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )

            db.add(task)
            db.commit()
            db.refresh(task)

            # Build response data
            task_data = {
                "task_id": str(task.id),
                "title": task.title,
                "description": task.description,
                "status": task.status.value,
                "due_date": task.due_date.isoformat() if task.due_date else None,
                "priority": task.priority.value if task.priority else None,
                "created_at": task.created_at.isoformat()
            }

            return create_success_response(
                task_data,
                f"Task '{clean_title}' created successfully"
            )

        finally:
            db.close()

    except ValueError as e:
        return create_error_response(str(e))
    except Exception as e:
        return create_error_response(
            "Failed to create task",
            str(e)
        )
