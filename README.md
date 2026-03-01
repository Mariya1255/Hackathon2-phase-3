---
title: AI Chatbot Todo Manager
emoji: 🤖
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
---

# AI Chatbot Todo Manager

An intelligent, conversational todo management system powered by AI agents and MCP (Model Context Protocol) architecture. Users manage their tasks through natural language conversations rather than traditional UI interactions.

## Features

- Natural language todo management through conversational AI
- Agent-driven architecture with no manual logic handling
- Stateless backend with database-persisted conversation state
- Multi-user support with secure authentication
- MCP tool-based data operations
- Conversation history and context maintenance

## Architecture

This application follows a pure agent-driven architecture:

- **Frontend**: ChatKit UI for conversational interface
- **Backend**: Stateless FastAPI server
- **AI Agent**: OpenAI Agents SDK with MCP tool integration
- **Database**: Neon Serverless PostgreSQL
- **ORM**: SQLModel
- **Authentication**: Better Auth

### Key Principles

1. **Agent-Driven**: All business logic handled by AI agents through MCP tools
2. **Stateless Backend**: No runtime memory; all state persisted in database
3. **MCP Tool Contract**: All data operations via defined tool interface
4. **Conversation-Centric**: Multi-turn dialogues with maintained context

## Tech Stack

- **Frontend**: ChatKit UI
- **Backend**: Python FastAPI + SQLModel
- **AI**: OpenAI Agents SDK
- **MCP**: Official MCP SDK
- **Database**: Neon Serverless PostgreSQL
- **Authentication**: Better Auth

## Prerequisites

- Node.js 18+
- Python 3.11+
- OpenAI API key
- Neon PostgreSQL database

## Setup

1. Clone the repository

2. Install backend dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

3. Install frontend dependencies:
   ```bash
   cd frontend
   npm install
   ```

4. Set up environment variables:
   ```bash
   # Backend .env
   DATABASE_URL=postgresql://...
   OPENAI_API_KEY=sk-...
   BETTER_AUTH_SECRET=your-secret-key

   # Frontend .env
   NEXT_PUBLIC_API_URL=http://localhost:8000
   ```

5. Start the development servers:
   ```bash
   # Terminal 1: Start backend
   cd backend
   uvicorn src.main:app --reload

   # Terminal 2: Start frontend
   cd frontend
   npm run dev
   ```

## API Endpoints

### Chat Endpoint
```
POST /api/{user_id}/chat

Input:
  - conversation_id (optional): UUID of existing conversation
  - message (required): User's natural language input

Output:
  - conversation_id: UUID of conversation
  - response: Agent's natural language response
  - tool_calls: Array of tools invoked
```

### Authentication
- `POST /api/auth/signup` - Register new user
- `POST /api/auth/signin` - Login user
- `POST /api/auth/signout` - Logout user

## MCP Tools

The agent interacts with the system through these MCP tools:

- `add_task(user_id, title, description?)` - Create new task
- `list_tasks(user_id, status?)` - List user's tasks
- `complete_task(user_id, task_id)` - Mark task as complete
- `delete_task(user_id, task_id)` - Delete task
- `update_task(user_id, task_id, title?, description?)` - Update task

## Usage Examples

**User**: "Add a task to buy groceries"
**Agent**: "I've added 'Buy groceries' to your task list."

**User**: "What are my tasks?"
**Agent**: "You have 3 tasks: 1) Buy groceries, 2) Finish report, 3) Call dentist"

**User**: "Mark the first one as done"
**Agent**: "I've marked 'Buy groceries' as complete. Great job!"

## Database Schema

- **conversations**: Stores conversation metadata
- **messages**: Stores conversation history (user and assistant messages)
- **tasks**: Stores user tasks with ownership and status

## Environment Variables

- `DATABASE_URL`: Neon PostgreSQL connection string
- `OPENAI_API_KEY`: OpenAI API key for agent
- `BETTER_AUTH_SECRET`: Secret for authentication
- `NEXT_PUBLIC_API_URL`: Frontend API URL

## Running with Docker

```bash
docker-compose up --build
```

The application will be available at:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- Health check: http://localhost:8000/health

## Development Approach

This project follows Spec-Driven Development (SDD) using Claude Code and Spec-Kit Plus:

1. Write specification (`/sp.specify`)
2. Generate implementation plan (`/sp.plan`)
3. Break into tasks (`/sp.tasks`)
4. Implement via Claude Code (`/sp.implement`)

All development is agent-driven with no manual coding.
