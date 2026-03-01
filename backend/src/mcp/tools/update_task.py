"""Update Task MCP Tool

This tool allows the AI agent to update task details.
It supports updating title, description, due_date, priority, and status.
"""

from datetime import datetime
from typing import Dict, Any, Optional
from uuid import UUID

from sqlmodel import Session, select

from src.mcp.server import mcp_server, validate_user_id, create_success_response, create_error_response
from src.models.task import Task, TaskStatus, TaskPriority
from src.database.database import get_session
from src.mcp.tools.add_task import parse_due_date, parse_priority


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


@mcp_server.tool()
async def update_task(
    user_id: str,
    task_id: Optional[str] = None,
    title_to_find: Optional[str] = None,
    new_title: Optional[str] = None,
    description: Optional[str] = None,
    due_date_text: Optional[str] = None,
    priority_text: Optional[str] = None,
    status: Optional[str] = None
) -> Dict[str, Any]:
    """Update a task's details.

    This tool updates task properties. The task can be identified by:
    - task_id: Direct UUID of the task
    - title_to_find: Task title or partial title match

    Updatable fields:
    - new_title: New task title
    - description: New task description
    - due_date_text: Natural language due date (e.g., "tomorrow", "next week")
    - priority_text: Natural language priority (e.g., "high", "urgent")
    - status: Task status ("pending", "in_progress", "complete")

    Args:
        user_id: User UUID string
        task_id: Optional task UUID string
        title_to_find: Optional task title to find
        new_title: Optional new task title
        description: Optional new description
        due_date_text: Optional natural language due date
        priority_text: Optional natural language priority
        status: Optional new status

    Returns:
        Success response with updated task details or error response

    Examples:
        update_task(user_id="...", task_id="...", new_title="New title")
        update_task(user_id="...", title_to_find="groceries", due_date_text="tomorrow")
        update_task(user_id="...", task_id="...", priority_text="high priority")
    """
    try:
        # Validate user_id
        user_uuid = validate_user_id(user_id)

        # Validate that at least one identifier is provided
        if not any([task_id, title_to_find]):
            return create_error_response(
                "Must provide task_id or title_to_find to identify the task"
            )

        # Validate that at least one update field is provided
        if not any([new_title, description, due_date_text, priority_text, status]):
            return create_error_response(
                "Must provide at least one field to update"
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
            elif title_to_find:
                task = find_task_by_title(db, user_uuid, title_to_find)
                if not task:
                    return create_error_response(f"No task found matching '{title_to_find}'")

            if not task:
                return create_error_response("Task not found")

            # Track what was updated
            updates = []

            # Update title
            if new_title:
                old_title = task.title
                task.title = new_title
                updates.append(f"title changed from '{old_title}' to '{new_title}'")

            # Update description
            if description is not None:  # Allow empty string to clear description
                task.description = description if description else None
                updates.append("description updated")

            # Update due_date
            if due_date_text:
                new_due_date = parse_due_date(due_date_text)
                if new_due_date:
                    task.due_date = new_due_date
                    updates.append(f"due date set to {new_due_date.strftime('%Y-%m-%d')}")
                else:
                    return create_error_response(f"Could not parse due date from '{due_date_text}'")

            # Update priority
            if priority_text:
                new_priority = parse_priority(priority_text)
                if new_priority:
                    task.priority = new_priority
                    updates.append(f"priority set to {new_priority.value}")
                else:
                    # Try direct enum value
                    try:
                        task.priority = TaskPriority(priority_text.lower())
                        updates.append(f"priority set to {priority_text.lower()}")
                    except ValueError:
                        return create_error_response(
                            f"Could not parse priority from '{priority_text}'. Use 'low', 'medium', or 'high'"
                        )

            # Update status
            if status:
                try:
                    new_status = TaskStatus(status.lower())
                    task.status = new_status
                    updates.append(f"status changed to {new_status.value}")
                except ValueError:
                    return create_error_response(
                        f"Invalid status: {status}. Must be 'pending', 'in_progress', or 'complete'"
                    )

            # Update timestamp
            task.updated_at = datetime.utcnow()

            # Save changes
            db.add(task)
            db.commit()
            db.refresh(task)

            # Build response
            task_data = {
                "task_id": str(task.id),
                "title": task.title,
                "description": task.description,
                "status": task.status.value,
                "due_date": task.due_date.isoformat() if task.due_date else None,
                "priority": task.priority.value if task.priority else None,
                "updated_at": task.updated_at.isoformat()
            }

            updates_summary = ", ".join(updates)
            return create_success_response(
                task_data,
                f"Task '{task.title}' updated: {updates_summary}"
            )

        finally:
            db.close()

    except ValueError as e:
        return create_error_response(str(e))
    except Exception as e:
        return create_error_response(
            "Failed to update task",
            str(e)
        )
