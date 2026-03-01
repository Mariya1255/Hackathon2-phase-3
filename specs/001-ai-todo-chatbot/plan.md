# Implementation Plan: AI Todo Chatbot (Incremental)

**Branch**: `001-ai-todo-chatbot` | **Date**: 2026-02-28 | **Spec**: [spec.md](./spec.md)

## Summary

Add conversational AI interface to existing todo management system. Builds on existing FastAPI backend and Next.js frontend. Adds MCP server, OpenAI Agents SDK, conversation storage, and ChatKit UI. Existing task management UI remains as alternative interface.

## Technical Context

**Language/Version**: Python 3.11+ (backend), TypeScript 5.x (frontend)
**Primary Dependencies**: FastAPI, SQLModel, OpenAI Agents SDK, MCP SDK, ChatKit UI, Better Auth
**Storage**: Neon Serverless PostgreSQL
**Testing**: pytest (backend), Vitest (frontend)
**Target Platform**: Web application (browser + server)
**Project Type**: Web (frontend + backend)
**Performance Goals**: API response < 3s, tool execution < 2s, 100 concurrent users
**Constraints**: Stateless backend, agent-only logic, no manual intent detection
**Scale/Scope**: Multi-user system, conversation-based interaction, 5 MCP tools

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Principle I: Agent-Driven Architecture
✓ PASS - All business logic handled by AI agent through MCP tools
✓ PASS - No manual intent detection or routing in application code

### Principle II: Stateless Backend
✓ PASS - FastAPI backend maintains no runtime state
✓ PASS - All conversation state persisted in database

### Principle III: MCP Tool Contract
✓ PASS - All data operations via MCP tools (add_task, list_tasks, complete_task, delete_task, update_task)
✓ PASS - Agent interacts only via tool interface

### Principle IV: Conversation-Centric Design
✓ PASS - Conversation history maintained in database
✓ PASS - Multi-turn dialogue support with context

### Principle V: Security and User Isolation
✓ PASS - Authentication enforced at API layer
✓ PASS - All MCP tools accept user_id parameter
✓ PASS - User data isolation enforced

## Existing Codebase Analysis

### Already Implemented

**Backend (FastAPI + SQLModel + Neon PostgreSQL):**
- ✓ User model with authentication (JWT)
- ✓ Task model (id, title, description, status, user_id, timestamps)
- ✓ Database connection with Neon PostgreSQL
- ✓ Auth routes (/api/auth/signin, /api/auth/signup)
- ✓ Task routes (/api/tasks)
- ✓ CORS middleware
- ✓ Alembic migrations

**Frontend (Next.js + TypeScript):**
- ✓ Auth pages (sign-in, sign-up)
- ✓ Dashboard with tasks page
- ✓ Auth context and hooks
- ✓ API client for backend calls
- ✓ Protected routes

### Missing Components for AI Chatbot

**Backend:**
- ✗ Conversation and Message models
- ✗ MCP server implementation
- ✗ OpenAI Agents SDK integration
- ✗ Chat endpoint (POST /api/{user_id}/chat)
- ✗ MCP tools (5 tools)
- ✗ Task model enhancements (due_date, priority fields)

**Frontend:**
- ✗ ChatKit UI integration
- ✗ Chat page/component
- ✗ Conversation management

## Project Structure

### Documentation (this feature)

```text
specs/001-ai-todo-chatbot/
├── plan.md              # This file (updated)
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output (updated)
├── quickstart.md        # Phase 1 output (updated)
├── contracts/           # Phase 1 output
│   └── chat-api.yaml    # OpenAPI spec
└── tasks.md             # Phase 2 output (via /sp.tasks)
```

### Source Code (incremental changes)

```text
backend/src/
├── main.py                     # MODIFY: Add chat router
├── api/
│   ├── chat.py                 # NEW: POST /api/{user_id}/chat
│   ├── auth.py                 # EXISTING: Keep as-is
│   └── tasks.py                # EXISTING: Keep as-is
├── models/
│   ├── user.py                 # EXISTING: Keep as-is
│   ├── task.py                 # MODIFY: Add due_date, priority
│   ├── conversation.py         # NEW: Conversation model
│   └── message.py              # NEW: Message model
├── mcp/                        # NEW: MCP server directory
│   ├── server.py               # NEW: MCP server setup
│   └── tools/                  # NEW: 5 MCP tools
│       ├── add_task.py
│       ├── list_tasks.py
│       ├── complete_task.py
│       ├── delete_task.py
│       └── update_task.py
├── agent/                      # NEW: Agent directory
│   └── orchestrator.py         # NEW: OpenAI Agents SDK
└── database/
    └── database.py             # EXISTING: Keep as-is

backend/alembic/versions/
└── YYYYMMDD_add_chat_models.py # NEW: Migration for conversations/messages

frontend/src/
├── app/
│   ├── chat/                   # NEW: Chat page
│   │   └── page.tsx
│   ├── dashboard/              # EXISTING: Keep as-is
│   │   └── tasks/
│   └── auth/                   # EXISTING: Keep as-is
├── components/
│   ├── ChatInterface.tsx       # NEW: ChatKit integration
│   ├── TodoList/               # EXISTING: Keep as-is
│   └── Auth/                   # EXISTING: Keep as-is
└── lib/
    ├── api-client.ts           # MODIFY: Add chat endpoint
    └── auth.ts                 # EXISTING: Keep as-is
```

**Structure Decision**: Incremental approach building on existing FastAPI backend and Next.js frontend. Add new models, MCP server, agent orchestration, and chat UI. Preserve existing task management interface as alternative to chat.

## Complexity Tracking

No constitutional violations. All principles satisfied.

## Phase 0: Research & Discovery

### Research Tasks

1. **OpenAI Agents SDK Integration**
   - Tool registration patterns
   - Conversation context management
   - Error handling strategies

2. **MCP SDK Implementation**
   - Server setup and tool definition
   - Parameter validation
   - Response formatting

3. **Better Auth + FastAPI Integration**
   - JWT token validation
   - User session management
   - CORS configuration

4. **Neon PostgreSQL Best Practices**
   - Connection pooling for serverless
   - Migration strategy with Alembic
   - Index optimization for conversation queries

5. **ChatKit UI Integration**
   - Message rendering
   - Tool feedback display
   - Conversation persistence

### Research Output

Document findings in `research.md` with:
- Technology integration patterns
- Configuration requirements
- Security considerations
- Performance optimization strategies

## Phase 1: Design & Contracts

### Data Model Design

Create `data-model.md` with:

**Users Table**
- id (UUID, PK)
- email (string, unique)
- created_at (timestamp)

**Tasks Table**
- id (UUID, PK)
- user_id (UUID, FK → users.id)
- title (string, max 200)
- description (text, nullable)
- status (enum: pending, complete)
- priority (enum: low, medium, high, nullable)
- due_date (timestamp, nullable)
- created_at (timestamp)
- updated_at (timestamp)
- Index: (user_id, status), (user_id, due_date)

**Conversations Table**
- id (UUID, PK)
- user_id (UUID, FK → users.id)
- created_at (timestamp)
- updated_at (timestamp)
- Index: (user_id, updated_at DESC)

**Messages Table**
- id (UUID, PK)
- conversation_id (UUID, FK → conversations.id)
- role (enum: user, assistant)
- content (text)
- tool_calls (jsonb, nullable)
- created_at (timestamp)
- Index: (conversation_id, created_at)

### API Contracts

Create `contracts/chat-api.yaml`:

```yaml
openapi: 3.0.0
paths:
  /api/{user_id}/chat:
    post:
      parameters:
        - name: user_id
          in: path
          required: true
          schema:
            type: string
            format: uuid
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required:
                - message
              properties:
                message:
                  type: string
                conversation_id:
                  type: string
                  format: uuid
      responses:
        200:
          content:
            application/json:
              schema:
                type: object
                properties:
                  conversation_id:
                    type: string
                    format: uuid
                  response:
                    type: string
                  tool_calls:
                    type: array
                    items:
                      type: object
        401:
          description: Unauthorized
        403:
          description: Forbidden
        500:
          description: Internal Server Error
```

### MCP Tool Definitions

**add_task**
- Input: user_id (UUID), title (string), description (string, optional), due_date (ISO8601, optional), priority (enum, optional)
- Output: task_id (UUID), confirmation message

**list_tasks**
- Input: user_id (UUID), status (enum, optional), due_date_filter (string, optional)
- Output: tasks array (id, title, status, due_date, priority)

**complete_task**
- Input: user_id (UUID), task_id (UUID)
- Output: success (boolean), confirmation message

**delete_task**
- Input: user_id (UUID), task_id (UUID)
- Output: success (boolean), confirmation message

**update_task**
- Input: user_id (UUID), task_id (UUID), title (string, optional), description (string, optional), due_date (ISO8601, optional), priority (enum, optional)
- Output: success (boolean), confirmation message

### Quickstart Guide

Create `quickstart.md`:

**Setup**
1. Install dependencies: `pip install -r backend/requirements.txt`, `npm install` in frontend
2. Configure environment: `.env` with DATABASE_URL, OPENAI_API_KEY, AUTH_SECRET
3. Run migrations: `alembic upgrade head`
4. Start backend: `uvicorn src.main:app --reload`
5. Start frontend: `npm run dev`

**Development Flow**
1. Backend receives POST /api/{user_id}/chat
2. Validate JWT token
3. Load conversation history from DB
4. Pass message + history to OpenAI Agent
5. Agent selects MCP tool(s)
6. MCP tool executes DB operation
7. Save message + response to DB
8. Return JSON response

**Testing**
- Unit: `pytest tests/unit`
- Integration: `pytest tests/integration`
- E2E: `pytest tests/e2e`

## Phase 2: Implementation Phases (Incremental)

### Phase 2.1: Database Schema Extension
**Status**: Extend existing schema
- Add due_date, priority fields to Task model
- Create Conversation model
- Create Message model
- Create Alembic migration
- Update indexes

### Phase 2.2: MCP Server Implementation
**Status**: New component
- Install MCP SDK (add to requirements.txt)
- Create backend/src/mcp/server.py
- Implement 5 MCP tools in backend/src/mcp/tools/
- Add user_id validation to all tools
- Test tool execution

### Phase 2.3: Agent Integration
**Status**: New component
- Install OpenAI Agents SDK (add to requirements.txt)
- Create backend/src/agent/orchestrator.py
- Register MCP tools with agent
- Implement conversation context loading
- Test agent intent detection

### Phase 2.4: Chat API Endpoint
**Status**: New endpoint
- Create backend/src/api/chat.py
- Implement POST /api/{user_id}/chat
- Integrate agent orchestrator
- Save messages to database
- Add to main.py router

### Phase 2.5: Frontend Chat UI
**Status**: New page
- Install ChatKit UI (add to package.json)
- Create frontend/src/app/chat/page.tsx
- Create frontend/src/components/ChatInterface.tsx
- Update frontend/src/lib/api-client.ts
- Add navigation link to chat

### Phase 2.6: Testing
**Status**: New tests
- Unit tests for MCP tools
- Integration tests for chat endpoint
- E2E tests for chat flow
- Test conversation persistence
- Test user isolation

### Phase 2.7: Documentation
**Status**: Update existing
- Update README with chat feature
- Document MCP tools
- Update API documentation
- Add chat usage examples

## Implementation Order

1. **Database Extension** (Phase 2.1) - Extend Task model, add Conversation/Message models
2. **MCP Server** (Phase 2.2) - Implement 5 tools with existing Task operations
3. **Agent Integration** (Phase 2.3) - Connect OpenAI Agents SDK with MCP tools
4. **Chat API** (Phase 2.4) - Create endpoint that uses agent + MCP
5. **Frontend Chat UI** (Phase 2.5) - Add ChatKit interface
6. **Testing** (Phase 2.6) - Verify all components work together
7. **Documentation** (Phase 2.7) - Update docs

## Reusable Components

**From Existing Codebase:**
- User authentication (JWT) - reuse as-is
- Database connection (Neon PostgreSQL) - reuse as-is
- Task CRUD operations - wrap in MCP tools
- Auth middleware - reuse for chat endpoint
- Frontend auth context - reuse as-is

**New Dependencies:**
```
# Backend (add to requirements.txt)
openai>=1.0.0
mcp-sdk>=0.1.0

# Frontend (add to package.json)
@openai/chatkit: "^1.0.0"
```

## Success Validation

- ✓ Existing task UI continues to work
- ✓ Chat interface accessible at /chat
- ✓ Agent interprets 90%+ of common phrases
- ✓ MCP tools execute correctly
- ✓ Conversation history persists
- ✓ User isolation maintained
- ✓ API response < 3s
- ✓ All tests passing
