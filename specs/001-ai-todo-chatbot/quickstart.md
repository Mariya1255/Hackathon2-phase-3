# Quickstart Guide: AI Todo Chatbot (Incremental)

**Feature**: 001-ai-todo-chatbot | **Date**: 2026-02-28

## Prerequisites

- Existing backend and frontend already running
- Python 3.11+ (already installed)
- Node.js 18+ (already installed)
- PostgreSQL (Neon account - already configured)
- OpenAI API key (NEW - required)

## Incremental Setup

### 1. Backend Extensions

```bash
cd backend

# Activate existing virtual environment
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install new dependencies
pip install openai>=1.0.0 mcp-sdk>=0.1.0

# Update requirements.txt
pip freeze > requirements.txt

# Add to .env
echo "OPENAI_API_KEY=sk-..." >> .env
```

### 2. Database Migration

```bash
# Create migration for new models
alembic revision --autogenerate -m "add_chat_support"

# Review migration file in alembic/versions/
# Edit if needed to handle status enum change

# Run migration
alembic upgrade head

# Verify new tables
psql $DATABASE_URL -c "\dt"
# Expected: user, task (modified), conversation (new), message (new)
```

### 3. Frontend Extensions

```bash
cd frontend

# Install new dependencies
npm install @openai/chatkit

# Update package.json automatically
```

## Running the Enhanced Application

### Start Backend (No Changes)

```bash
cd backend
source venv/bin/activate
uvicorn src.main:app --reload --port 8000
```

Backend runs at: http://localhost:8000

### Start Frontend (No Changes)

```bash
cd frontend
npm run dev
```

Frontend runs at: http://localhost:3000

## New Features

### Chat Interface

Access at: http://localhost:3000/chat

**Example Interactions:**
- "Add a task to buy groceries tomorrow"
- "Show me my tasks"
- "Mark the first task as complete"
- "What's due this week?"

### Existing Task UI

Still accessible at: http://localhost:3000/dashboard/tasks

Both interfaces work with the same task data.

## Development Workflow (Updated)

### Request Flow for Chat

1. **User sends message** → Frontend POST /api/{user_id}/chat (NEW)
2. **Backend validates JWT** → Existing auth middleware (REUSE)
3. **Load conversation history** → Query message table (NEW)
4. **Agent processes message** → OpenAI Agents SDK (NEW)
5. **Agent selects MCP tool** → Based on intent (NEW)
6. **MCP tool executes** → Wraps existing task operations (NEW)
7. **Save message + response** → Insert into message table (NEW)
8. **Return JSON response** → Frontend displays (NEW)

### Request Flow for Traditional Task UI

1. **User clicks button** → Frontend calls /api/tasks (EXISTING)
2. **Backend validates JWT** → Existing auth middleware (EXISTING)
3. **CRUD operation** → Direct database access (EXISTING)
4. **Return JSON** → Frontend updates UI (EXISTING)

Both flows use the same Task table and authentication.

### Example Request

```bash
curl -X POST http://localhost:8000/api/{user_id}/chat \
  -H "Authorization: Bearer {jwt_token}" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Add a task to buy groceries tomorrow"
  }'
```

### Example Response

```json
{
  "conversation_id": "550e8400-e29b-41d4-a716-446655440000",
  "response": "I've added 'buy groceries' to your task list with a due date of tomorrow.",
  "tool_calls": [
    {
      "tool": "add_task",
      "input": {
        "user_id": "...",
        "title": "buy groceries",
        "due_date": "2026-03-01T00:00:00Z"
      },
      "output": {
        "task_id": "...",
        "message": "Task created successfully"
      }
    }
  ]
}
```

## MCP Tools Reference

### add_task

**Purpose**: Create new task

**Input**:
- user_id (UUID, required)
- title (string, required, max 200 chars)
- description (string, optional)
- due_date (ISO8601, optional)
- priority (enum: low/medium/high, optional)

**Output**:
- task_id (UUID)
- message (string)

**Example**:
```python
result = await add_task(
    user_id="...",
    title="Buy groceries",
    due_date="2026-03-01T00:00:00Z",
    priority="medium"
)
```

### list_tasks

**Purpose**: Retrieve user's tasks

**Input**:
- user_id (UUID, required)
- status (enum: pending/complete, optional)
- due_date_filter (string, optional: "today", "week", "overdue")

**Output**:
- tasks (array of Task objects)

**Example**:
```python
tasks = await list_tasks(user_id="...", status="pending")
```

### complete_task

**Purpose**: Mark task as complete

**Input**:
- user_id (UUID, required)
- task_id (UUID, required)

**Output**:
- success (boolean)
- message (string)

**Example**:
```python
result = await complete_task(user_id="...", task_id="...")
```

### delete_task

**Purpose**: Remove task

**Input**:
- user_id (UUID, required)
- task_id (UUID, required)

**Output**:
- success (boolean)
- message (string)

**Example**:
```python
result = await delete_task(user_id="...", task_id="...")
```

### update_task

**Purpose**: Modify task properties

**Input**:
- user_id (UUID, required)
- task_id (UUID, required)
- title (string, optional)
- description (string, optional)
- due_date (ISO8601, optional)
- priority (enum, optional)

**Output**:
- success (boolean)
- message (string)

**Example**:
```python
result = await update_task(
    user_id="...",
    task_id="...",
    title="Buy groceries and cook dinner",
    priority="high"
)
```

## Testing

### Unit Tests

```bash
cd backend
pytest tests/unit -v
```

Tests:
- MCP tool functions
- Database models
- Authentication middleware

### Integration Tests

```bash
pytest tests/integration -v
```

Tests:
- API endpoint flows
- Agent + MCP integration
- Database operations

### E2E Tests

```bash
pytest tests/e2e -v
```

Tests:
- Complete user workflows
- Conversation persistence
- User isolation

### Frontend Tests

```bash
cd frontend
npm test
```

## Common Issues

### Database Connection Failed

**Problem**: Cannot connect to Neon PostgreSQL

**Solution**:
- Verify DATABASE_URL in .env
- Check Neon dashboard for connection string
- Ensure IP allowlist includes your IP

### Agent Not Responding

**Problem**: Agent returns empty response

**Solution**:
- Verify OPENAI_API_KEY is valid
- Check OpenAI API quota
- Review backend logs for errors

### CORS Error

**Problem**: Frontend cannot call backend API

**Solution**:
- Add frontend URL to CORS_ORIGINS in backend .env
- Restart backend server
- Clear browser cache

### Authentication Failed

**Problem**: 401 Unauthorized error

**Solution**:
- Verify JWT token is included in Authorization header
- Check token expiration
- Ensure AUTH_SECRET matches between frontend and backend

## Debugging

### Enable Debug Logging

Backend:
```python
# src/main.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

Frontend:
```typescript
// Enable React DevTools
console.log('Debug mode enabled');
```

### View Database State

```bash
# Connect to database
psql $DATABASE_URL

# View recent tasks
SELECT * FROM tasks ORDER BY created_at DESC LIMIT 10;

# View conversations
SELECT * FROM conversations ORDER BY updated_at DESC LIMIT 10;

# View messages
SELECT * FROM messages WHERE conversation_id = '...' ORDER BY created_at;
```

### Monitor API Requests

```bash
# Backend logs
tail -f backend/logs/app.log

# Frontend network tab
# Open browser DevTools → Network → Filter: Fetch/XHR
```

## Production Deployment

### Backend (Docker)

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY src/ ./src/
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Frontend (Vercel)

```bash
cd frontend
vercel deploy --prod
```

### Environment Variables

Production .env:
```
DATABASE_URL=postgresql://prod-user:pass@neon-prod/db
OPENAI_API_KEY=sk-prod-...
AUTH_SECRET=prod-secret-key
CORS_ORIGINS=https://yourdomain.com
```

## Performance Optimization

### Database Indexes

Ensure indexes exist:
```sql
CREATE INDEX IF NOT EXISTS ix_tasks_user_status ON tasks(user_id, status);
CREATE INDEX IF NOT EXISTS ix_tasks_user_due_date ON tasks(user_id, due_date);
CREATE INDEX IF NOT EXISTS ix_conversations_user_updated ON conversations(user_id, updated_at DESC);
CREATE INDEX IF NOT EXISTS ix_messages_conversation_created ON messages(conversation_id, created_at);
```

### Connection Pooling

Backend config:
```python
engine = create_engine(
    DATABASE_URL,
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True
)
```

### Caching

Consider caching:
- User authentication (Redis)
- Recent conversations (in-memory)
- Task counts (Redis with TTL)

## Security Checklist

- [ ] JWT tokens validated on every request
- [ ] User ID from token matches path parameter
- [ ] All MCP tools enforce user_id validation
- [ ] Database queries scoped to authenticated user
- [ ] HTTPS enabled in production
- [ ] Secrets stored in environment variables
- [ ] CORS configured for production domain only
- [ ] Rate limiting enabled (10 req/min per user)
- [ ] Input validation on all endpoints
- [ ] SQL injection prevention via parameterized queries

## Next Steps

1. Run `/sp.tasks` to generate implementation tasks
2. Execute tasks in order: DB → MCP → Agent → Backend → Auth → Frontend → Testing → Deploy
3. Test each component before moving to next
4. Deploy to staging environment
5. Run E2E tests on staging
6. Deploy to production
