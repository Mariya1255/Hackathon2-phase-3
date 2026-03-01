"""Delete Task MCP Tool

This tool allows the AI agent to delete tasks.
It supports deletion by task_id, title, or bulk deletion of completed tasks.
"""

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


@mcp_server.tool()
async def delete_task(
    user_id: str,
    task_id: Optional[str] = None,
    title: Optional[str] = None,
    delete_completed: bool = False
) -> Dict[str, Any]:
    """Delete a task or multiple tasks.

    This tool deletes tasks. It supports:
    - Deleting a specific task by task_id
    - Deleting a specific task by title (partial match)
    - Bulk deleting all completed tasks (delete_completed=True)

    Args:
        user_id: User UUID string
        task_id: Optional task UUID string
        title: Optional task title or partial title
        delete_completed: If True, delete all completed tasks

    Returns:
        Success response with deletion details or error response

    Examples:
        delete_task(user_id="...", task_id="...")
        delete_task(user_id="...", title="buy groceries")
        delete_task(user_id="...", delete_completed=True)
    """
    try:
        # Validate user_id
        user_uuid = validate_user_id(user_id)

        # Get database session
        db: Session = next(get_session())
        try:
            # Bulk delete completed tasks
            if delete_completed:
                query = select(Task).where(
                    Task.user_id == user_uuid,
                    Task.status == TaskStatus.COMPLETE
                )
                completed_tasks = db.exec(query).all()

                if not completed_tasks:
                    return create_success_response(
                        {"deleted_count": 0},
                        "No completed tasks to delete"
                    )

                # Delete all completed tasks
                for task in completed_tasks:
                    db.delete(task)

                db.commit()

                return create_success_response(
                    {
                        "deleted_count": len(completed_tasks),
                        "deleted_tasks": [task.title for task in completed_tasks]
                    },
                    f"Deleted {len(completed_tasks)} completed task(s)"
                )

            # Validate that at least one identifier is provided for single delete
            if not any([task_id, title]):
                return create_error_response(
                    "Must provide task_id, title, or set delete_completed=True"
                )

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

            if not task:
                return create_error_response("Task not found")

            # Store task info before deletion
            task_title = task.title
            task_id_str = str(task.id)

            # Delete the task
            db.delete(task)
            db.commit()

            return create_success_response(
                {
                    "task_id": task_id_str,
                    "title": task_title,
                    "deleted": True
                },
                f"Task '{task_title}' deleted successfully"
            )

        finally:
            db.close()

    except ValueError as e:
        return create_error_response(str(e))
    except Exception as e:
        return create_error_response(
            "Failed to delete task",
            str(e)
        )
