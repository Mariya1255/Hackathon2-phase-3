"""Complete Task MCP Tool

This tool allows the AI agent to mark tasks as complete.
It supports task identification by task_id, title, or position.
"""

from datetime import datetime
from typing import Dict, Any, Optional
from uuid import UUID

from sqlmodel import Session, select

from src.mcp.server import mcp_server, validate_user_id, create_success_response, create_error_response
from src.models.task import Task, TaskStatus
from src.database.database import get_session


def find_task_by_title(db: Session, user_id: UUID, title: str) -> Optional[Task]:
    """Find a task by partial title match.

    Args:
        db: Database session
        user_id: User UUID
        title: Task title or partial title

    Returns:
        Task object or None if not found
    """
    # Try exact match first
    query = select(Task).where(
        Task.user_id == user_id,
        Task.title.ilike(title)
    )
    task = db.exec(query).first()
    if task:
        return task

    # Try partial match (case-insensitive)
    query = select(Task).where(
        Task.user_id == user_id,
        Task.title.ilike(f"%{title}%")
    )
    task = db.exec(query).first()
    return task


def find_task_by_position(db: Session, user_id: UUID, position: int) -> Optional[Task]:
    """Find a task by its position in the list.

    Args:
        db: Database session
        user_id: User UUID
        position: 1-based position (e.g., 1 for first task)

    Returns:
        Task object or None if position is out of range
    """
    if position < 1:
        return None

    # Get tasks ordered by due_date, then created_at
    query = select(Task).where(
        Task.user_id == user_id
    ).order_by(
        Task.due_date.asc().nullslast(),
        Task.created_at.desc()
    )

    tasks = db.exec(query).all()

    if position > len(tasks):
        return None

    return tasks[position - 1]


@mcp_server.tool()
async def complete_task(
    user_id: str,
    task_id: Optional[str] = None,
    title: Optional[str] = None,
    position: Optional[int] = None
) -> Dict[str, Any]:
    """Mark a task as complete.

    This tool marks a task as complete. The task can be identified by:
    - task_id: Direct UUID of the task
    - title: Task title or partial title match
    - position: Position in the task list (1-based, e.g., 1 for first task)

    Args:
        user_id: User UUID string
        task_id: Optional task UUID string
        title: Optional task title or partial title
        position: Optional 1-based position in task list

    Returns:
        Success response with task details or error response

    Examples:
        complete_task(user_id="...", task_id="...")
        complete_task(user_id="...", title="buy groceries")
        complete_task(user_id="...", position=1)
    """
    try:
        # Validate user_id
        user_uuid = validate_user_id(user_id)

        # Validate that at least one identifier is provided
        if not any([task_id, title, position]):
            return create_error_response(
                "Must provide task_id, title, or position to identify the task"
            )

        # Get database session
        db: Session = next(get_session())
        try:
            task = None

            # Find task by task_id
            if task_id:
                try:
                    task_uuid = UUID(task_id)
                    task = db.get(Task, task_uuid)
                    if task and task.user_id != user_uuid:
                        return create_error_response("Task not found or not authorized")
                except (ValueError, AttributeError):
                    return create_error_response("Invalid task_id format")

            # Find task by title
            elif title:
                task = find_task_by_title(db, user_uuid, title)
                if not task:
                    return create_error_response(f"No task found matching '{title}'")

            # Find task by position
            elif position:
                task = find_task_by_position(db, user_uuid, position)
                if not task:
                    return create_error_response(f"No task found at position {position}")

            if not task:
                return create_error_response("Task not found")

            # Check if already complete
            if task.status == TaskStatus.COMPLETE:
                return create_success_response(
                    {
                        "task_id": str(task.id),
                        "title": task.title,
                        "status": task.status.value
                    },
                    f"Task '{task.title}' was already marked as complete"
                )

            # Mark task as complete
            task.status = TaskStatus.COMPLETE
            task.updated_at = datetime.utcnow()
            db.add(task)
            db.commit()
            db.refresh(task)

            return create_success_response(
                {
                    "task_id": str(task.id),
                    "title": task.title,
                    "status": task.status.value,
                    "completed_at": task.updated_at.isoformat()
                },
                f"Task '{task.title}' marked as complete! 🎉"
            )

        finally:
            db.close()

    except ValueError as e:
        return create_error_response(str(e))
    except Exception as e:
        return create_error_response(
            "Failed to complete task",
            str(e)
        )
