# Research: AI Todo Chatbot

**Feature**: 001-ai-todo-chatbot | **Date**: 2026-02-28

## OpenAI Agents SDK Integration

### Decision
Use OpenAI Agents SDK with MCP tool registration for agent orchestration.

### Rationale
- Native support for tool calling and function execution
- Built-in conversation context management
- Handles intent detection through natural language understanding
- Integrates seamlessly with MCP SDK

### Implementation Pattern
```python
from openai import OpenAI
from mcp import MCPServer

# Register MCP tools with agent
agent = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
tools = mcp_server.get_tool_definitions()

# Execute agent with conversation history
response = agent.chat.completions.create(
    model="gpt-4",
    messages=conversation_history,
    tools=tools
)
```

### Key Considerations
- Tool definitions must match MCP schema exactly
- Conversation history loaded from DB before each request
- Agent responses include tool_calls array for transparency
- Error handling for tool execution failures

## MCP SDK Implementation

### Decision
Use official MCP SDK for tool server implementation with FastAPI integration.

### Rationale
- Standard protocol for AI-tool communication
- Type-safe tool definitions
- Built-in parameter validation
- Supports async operations

### Implementation Pattern
```python
from mcp import MCPServer, Tool

mcp_server = MCPServer()

@mcp_server.tool()
async def add_task(user_id: str, title: str, description: str = None):
    # Validate user_id
    # Create task in database
    # Return task_id and confirmation
    pass
```

### Key Considerations
- All tools accept user_id as first parameter
- Parameter validation at tool level
- Return structured responses (success, data, message)
- Handle database errors gracefully

## Better Auth + FastAPI Integration

### Decision
Use Better Auth for JWT-based authentication with FastAPI middleware.

### Rationale
- Modern auth library with JWT support
- Easy integration with FastAPI
- Supports user registration and login flows
- Handles token refresh automatically

### Implementation Pattern
```python
from fastapi import Depends, HTTPException
from better_auth import verify_token

async def get_current_user(token: str = Depends(oauth2_scheme)):
    user = verify_token(token)
    if not user:
        raise HTTPException(status_code=401)
    return user

@app.post("/api/{user_id}/chat")
async def chat(user_id: str, user = Depends(get_current_user)):
    if user.id != user_id:
        raise HTTPException(status_code=403)
    # Process chat request
```

### Key Considerations
- JWT tokens validated on every request
- User ID from token must match path parameter
- CORS configured for frontend domain
- Token expiration handled by Better Auth

## Neon PostgreSQL Best Practices

### Decision
Use connection pooling with SQLModel ORM and Alembic for migrations.

### Rationale
- Neon optimized for serverless workloads
- Connection pooling reduces latency
- SQLModel provides type-safe queries
- Alembic handles schema evolution

### Implementation Pattern
```python
from sqlmodel import create_engine, Session
from sqlalchemy.pool import NullPool

# Neon connection with pooling
engine = create_engine(
    DATABASE_URL,
    poolclass=NullPool,  # Serverless-friendly
    echo=False
)

def get_session():
    with Session(engine) as session:
        yield session
```

### Key Considerations
- Use NullPool for serverless environments
- Index on (user_id, updated_at) for conversation queries
- Index on (user_id, status) for task filtering
- Composite index on (conversation_id, created_at) for message ordering

### Migration Strategy
- Alembic for schema versioning
- Auto-generate migrations from SQLModel models
- Test migrations on staging before production
- Rollback plan for each migration

## ChatKit UI Integration

### Decision
Use OpenAI ChatKit React components for chat interface.

### Rationale
- Pre-built chat UI components
- Message rendering with markdown support
- Tool execution feedback display
- Conversation history management

### Implementation Pattern
```typescript
import { ChatInterface } from '@openai/chatkit';

function TodoChat() {
  const [messages, setMessages] = useState([]);

  const handleSend = async (message: string) => {
    const response = await fetch(`/api/${userId}/chat`, {
      method: 'POST',
      body: JSON.stringify({ message, conversation_id: conversationId })
    });
    const data = await response.json();
    setMessages([...messages, { role: 'user', content: message },
                              { role: 'assistant', content: data.response }]);
  };

  return <ChatInterface messages={messages} onSend={handleSend} />;
}
```

### Key Considerations
- Store conversation_id in component state
- Display tool_calls as system messages
- Handle loading states during API calls
- Persist conversation history to localStorage for offline viewing

## Performance Optimization

### Database Query Optimization
- Use SELECT with specific columns (avoid SELECT *)
- Limit conversation history to last 50 messages
- Paginate task lists for users with 100+ tasks
- Use prepared statements for repeated queries

### API Response Time
- Load conversation history async
- Stream agent responses if supported
- Cache user authentication for request duration
- Use connection pooling for database

### Concurrent User Handling
- Stateless backend enables horizontal scaling
- Database connection pool sized for expected load
- Rate limiting per user (10 requests/minute)
- Queue long-running agent requests

## Security Considerations

### Authentication
- JWT tokens with 24-hour expiration
- Refresh tokens for extended sessions
- Secure token storage (httpOnly cookies)
- CSRF protection for state-changing operations

### Authorization
- User ID validation on every MCP tool call
- Database queries filtered by user_id
- No cross-user data access
- Audit logging for sensitive operations

### Input Validation
- Sanitize user input before storage
- Validate task title length (max 200 chars)
- Validate due_date format (ISO8601)
- Prevent SQL injection via parameterized queries

### Data Protection
- Encrypt sensitive data at rest
- Use HTTPS for all API communication
- Environment variables for secrets
- No credentials in code or logs

## Error Handling Strategy

### Agent Errors
- Timeout after 30 seconds
- Retry failed tool calls once
- Fallback to clarifying question if intent unclear
- Log errors for debugging

### Database Errors
- Connection retry with exponential backoff
- Transaction rollback on failure
- User-friendly error messages
- Alert on repeated failures

### API Errors
- 401 for authentication failures
- 403 for authorization failures
- 422 for validation errors
- 500 for unexpected errors
- Include error details in response

## Testing Strategy

### Unit Tests
- Test each MCP tool independently
- Mock database for tool tests
- Test agent intent detection
- Test authentication middleware

### Integration Tests
- Test full API endpoint flow
- Test agent + MCP tool integration
- Test database operations
- Test error handling

### E2E Tests
- Test complete user flows
- Test conversation persistence
- Test user isolation
- Test concurrent requests

### Performance Tests
- Load test with 100 concurrent users
- Measure API response times
- Measure tool execution times
- Identify bottlenecks
