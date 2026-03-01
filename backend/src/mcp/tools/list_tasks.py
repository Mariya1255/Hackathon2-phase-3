"""List Tasks MCP Tool

This tool allows the AI agent to retrieve and filter tasks for a user.
It supports filtering by status, date range, and priority.
"""

from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from uuid import UUID

from sqlmodel import Session, select

from src.mcp.server import mcp_server, validate_user_id, create_success_response, create_error_response
from src.models.task import Task, TaskStatus, TaskPriority
from src.database.database import get_session


def format_task_list(tasks: List[Task]) -> str:
    """Format task list into a readable string.

    Args:
        tasks: List of Task objects

    Returns:
        Formatted string representation of tasks
    """
    if not tasks:
        return "You have no tasks."

    lines = [f"You have {len(tasks)} task(s):\n"]

    for i, task in enumerate(tasks, 1):
        status_emoji = "✓" if task.status == TaskStatus.COMPLETE else "○"
        priority_text = f" [{task.priority.value.upper()}]" if task.priority else ""
        due_text = ""

        if task.due_date:
            now = datetime.utcnow()
            days_until = (task.due_date - now).days

            if days_until < 0:
                due_text = " (OVERDUE)"
            elif days_until == 0:
                due_text = " (due today)"
            elif days_until == 1:
                due_text = " (due tomorrow)"
            elif days_until <= 7:
                due_text = f" (due in {days_until} days)"

        line = f"{i}. {status_emoji} {task.title}{priority_text}{due_text}"
        if task.description:
            line += f"\n   {task.description}"

        lines.append(line)

    return "\n".join(lines)


@mcp_server.tool()
async def list_tasks(
    user_id: str,
    status: Optional[str] = None,
    date_filter: Optional[str] = None,
    priority: Optional[str] = None
) -> Dict[str, Any]:
    """List tasks for the user with optional filters.

    This tool retrieves tasks and can filter by status, date range, and priority.

    Args:
        user_id: User UUID string
        status: Optional status filter ("pending", "in_progress", "complete")
        date_filter: Optional date filter ("today", "this_week", "overdue")
        priority: Optional priority filter ("low", "medium", "high")

    Returns:
        Success response with task list or error response

    Examples:
        list_tasks(user_id="...", status="pending")
        list_tasks(user_id="...", date_filter="today")
        list_tasks(user_id="...", priority="high", status="pending")
    """
    try:
        # Validate user_id
        user_uuid = validate_user_id(user_id)

        # Get database session
        db: Session = next(get_session())
        try:
            # Build query
            query = select(Task).where(Task.user_id == user_uuid)

            # Apply status filter
            if status:
                try:
                    status_enum = TaskStatus(status.lower())
                    query = query.where(Task.status == status_enum)
                except ValueError:
                    return create_error_response(
                        f"Invalid status: {status}. Must be 'pending', 'in_progress', or 'complete'"
                    )

            # Apply priority filter
            if priority:
                try:
                    priority_enum = TaskPriority(priority.lower())
                    query = query.where(Task.priority == priority_enum)
                except ValueError:
                    return create_error_response(
                        f"Invalid priority: {priority}. Must be 'low', 'medium', or 'high'"
                    )

            # Apply date filter
            now = datetime.utcnow()
            if date_filter:
                date_filter_lower = date_filter.lower()

                if date_filter_lower == "today":
                    # Tasks due today
                    start_of_day = now.replace(hour=0, minute=0, second=0, microsecond=0)
                    end_of_day = now.replace(hour=23, minute=59, second=59, microsecond=999999)
                    query = query.where(
                        Task.due_date >= start_of_day,
                        Task.due_date <= end_of_day
                    )

                elif date_filter_lower == "this_week" or date_filter_lower == "this week":
                    # Tasks due this week (until Sunday)
                    days_until_sunday = 6 - now.weekday()
                    end_of_week = (now + timedelta(days=days_until_sunday)).replace(
                        hour=23, minute=59, second=59, microsecond=999999
                    )
                    query = query.where(
                        Task.due_date >= now,
                        Task.due_date <= end_of_week
                    )

                elif date_filter_lower == "overdue":
                    # Tasks with due_date in the past and not complete
                    query = query.where(
                        Task.due_date < now,
                        Task.status != TaskStatus.COMPLETE
                    )

                else:
                    return create_error_response(
                        f"Invalid date_filter: {date_filter}. Must be 'today', 'this_week', or 'overdue'"
                    )

            # Order by due_date (nulls last), then by created_at
            query = query.order_by(
                Task.due_date.asc().nullslast(),
                Task.created_at.desc()
            )

            # Execute query
            tasks = db.exec(query).all()

            # Format tasks for response
            task_list = [
                {
                    "task_id": str(task.id),
                    "title": task.title,
                    "description": task.description,
                    "status": task.status.value,
                    "due_date": task.due_date.isoformat() if task.due_date else None,
                    "priority": task.priority.value if task.priority else None,
                    "created_at": task.created_at.isoformat()
                }
                for task in tasks
            ]

            # Create readable summary
            readable_summary = format_task_list(tasks)

            return create_success_response(
                {
                    "tasks": task_list,
                    "count": len(tasks),
                    "summary": readable_summary
                },
                f"Found {len(tasks)} task(s)"
            )

        finally:
            db.close()

    except ValueError as e:
        return create_error_response(str(e))
    except Exception as e:
        return create_error_response(
            "Failed to list tasks",
            str(e)
        )
