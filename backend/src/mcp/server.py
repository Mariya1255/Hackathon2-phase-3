"""MCP Server for Task Management Tools

This module sets up the MCP (Model Context Protocol) server that provides
task management tools to the AI agent.
"""

from typing import Dict, Any, List
from uuid import UUID
import logging

logger = logging.getLogger(__name__)

# MCP server placeholder - tools will be registered here
class MCPServerPlaceholder:
    """Placeholder for MCP server functionality"""
    def list_tools(self) -> List[Dict[str, Any]]:
        """Return empty list of tools for now"""
        return []

# Initialize MCP server placeholder
mcp_server = MCPServerPlaceholder()


def validate_user_id(user_id: str) -> UUID:
    """Validate and convert user_id string to UUID.

    Args:
        user_id: User ID string to validate

    Returns:
        UUID object

    Raises:
        ValueError: If user_id is not a valid UUID
    """
    try:
        return UUID(user_id)
    except (ValueError, AttributeError) as e:
        logger.error(f"Invalid user_id format: {user_id}")
        raise ValueError(f"Invalid user_id: must be a valid UUID") from e


def create_success_response(data: Any, message: str = "Success") -> Dict[str, Any]:
    """Create a standardized success response.

    Args:
        data: Response data
        message: Success message

    Returns:
        Structured response dictionary
    """
    return {
        "success": True,
        "data": data,
        "message": message
    }


def create_error_response(error: str, details: str = None) -> Dict[str, Any]:
    """Create a standardized error response.

    Args:
        error: Error message
        details: Additional error details

    Returns:
        Structured error response dictionary
    """
    response = {
        "success": False,
        "error": error
    }
    if details:
        response["details"] = details
    return response


def get_tool_definitions() -> List[Dict[str, Any]]:
    """Get all registered MCP tool definitions for OpenAI agent.

    Returns:
        List of tool definition dictionaries compatible with OpenAI API
    """
    # This will be populated as tools are registered
    return mcp_server.list_tools()


# Tool registration will happen in individual tool modules
# Each tool module will import mcp_server and use @mcp_server.tool() decorator
