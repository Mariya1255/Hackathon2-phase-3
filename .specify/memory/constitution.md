<!-- SYNC IMPACT REPORT
Version change: 1.1.0 → 2.0.0
Modified principles: Complete rewrite for MCP-based AI chatbot architecture
Added sections: Agent-Driven Architecture, MCP Tool Contract, Conversation Management, Natural Language Interface
Removed sections: Manual REST API principles, Next.js frontend requirements
Templates requiring updates:
- .specify/templates/plan-template.md ⚠ pending review
- .specify/templates/spec-template.md ⚠ pending review
- .specify/templates/tasks-template.md ⚠ pending review
- .specify/templates/commands/*.md ⚠ pending review
Follow-up TODOs: Validate MCP SDK integration patterns in plan template
Rationale: MAJOR version bump due to fundamental architectural change from manual REST API to agent-driven MCP architecture
-->

# AI Chatbot Todo Manager Constitution

## Core Principles

### I. Agent-Driven Architecture
All business logic MUST be handled by AI agents through MCP tools. No manual intent detection, routing, or logic handling is permitted in the application code. The system operates purely through agent-tool interactions.

**Rationale**: Ensures the system remains flexible, maintainable, and leverages AI capabilities fully without hardcoded logic paths.

### II. Stateless Backend
The FastAPI backend MUST NOT maintain runtime memory or session state between requests. All conversation state MUST be persisted in the database. Each request is independent and self-contained.

**Rationale**: Enables horizontal scaling, simplifies deployment, and ensures reliability through database-backed state management.

### III. MCP Tool Contract
All data operations MUST be performed exclusively through MCP tools. The agent interacts with the system only via the defined tool interface. Direct database access outside of MCP tools is prohibited.

**Rationale**: Maintains clear separation of concerns, enables tool reusability, and provides a consistent interface for agent interactions.

### IV. Conversation-Centric Design
User interactions are conversation-based, not transaction-based. The system MUST maintain conversation history and context to enable natural, multi-turn dialogues.

**Rationale**: Provides superior user experience through natural language interaction and contextual understanding.

### V. Security and User Isolation
User authentication MUST be enforced at the API layer. All MCP tools MUST accept user_id as a parameter and enforce data isolation. Users can only access their own tasks and conversations.

**Rationale**: Protects user data, ensures privacy, and prevents unauthorized access in a multi-user environment.

## Key Standards

### Technology Stack
- **Frontend**: ChatKit UI
- **Backend**: FastAPI + SQLModel
- **AI**: OpenAI Agents SDK
- **MCP**: Official MCP SDK
- **Database**: Neon Serverless PostgreSQL
- **Authentication**: Better Auth

### Chat Endpoint Contract
```
POST /api/{user_id}/chat

Input:
  - conversation_id (optional): UUID of existing conversation
  - message (required): User's natural language input

Output:
  - conversation_id: UUID of conversation
  - response: Agent's natural language response
  - tool_calls: Array of tools invoked (for transparency)
```

### MCP Tools (Required)
All tools MUST accept user_id as the first parameter for security enforcement:

1. **add_task**(user_id, title, description?)
2. **list_tasks**(user_id, status?)
3. **complete_task**(user_id, task_id)
4. **delete_task**(user_id, task_id)
5. **update_task**(user_id, task_id, title?, description?)

### Agent Behavior Requirements
The agent MUST:
- Detect user intent from natural language
- Call the appropriate MCP tool(s)
- Confirm actions before execution when ambiguous
- Handle errors gracefully with user-friendly messages
- Ask clarifying questions when task details are unclear
- Provide conversational, helpful responses

### Database Schema Requirements
Minimum required tables:
- **conversations**: id, user_id, created_at, updated_at
- **messages**: id, conversation_id, role (user/assistant), content, tool_calls, created_at
- **tasks**: id, user_id, title, description, status, created_at, updated_at

### Error Handling Standards
- **401 Unauthorized**: Invalid or missing authentication
- **403 Forbidden**: User attempting to access another user's data
- **404 Not Found**: Task or conversation not found
- **422 Unprocessable Entity**: Invalid tool parameters
- **500 Internal Server Error**: Unexpected system errors

All errors MUST return JSON with `error` and `detail` fields.

## Constraints

### Architectural Constraints
- Backend MUST be stateless (no in-memory session storage)
- All state MUST be persisted in database
- Agents MUST interact only through MCP tools
- No manual intent detection or routing logic
- No hardcoded conversation flows

### Technology Constraints
The technology stack is fixed:
- ChatKit UI for frontend
- FastAPI for backend
- OpenAI Agents SDK for AI
- Official MCP SDK for tool integration
- Neon PostgreSQL for database
- Better Auth for authentication

### Security Constraints
- All API endpoints MUST require authentication
- All MCP tools MUST enforce user_id validation
- Database queries MUST be scoped to authenticated user
- JWT tokens MUST be validated on every request
- Secrets MUST be stored in environment variables

### Implementation Constraints
- No manual coding; all implementation via Claude Code
- All functionality MUST map to approved specifications
- Follow spec → plan → tasks → execution workflow
- Agent-driven only; no fallback to manual logic

## Success Criteria

### Functional Requirements
- Users can manage todos through natural language conversation
- Agent correctly interprets intent and calls appropriate MCP tools
- Conversation history is maintained across sessions
- All CRUD operations work correctly through chat interface
- Multi-turn conversations maintain context

### Agent Performance
- Agent detects intent accurately (>90% success rate)
- Agent asks clarifying questions when needed
- Agent confirms destructive actions (delete, complete)
- Agent handles errors gracefully with helpful messages
- Agent provides conversational, natural responses

### Security & Isolation
- Users can only access their own tasks and conversations
- Unauthorized requests return 401 Unauthorized
- Cross-user data access attempts return 403 Forbidden
- JWT validation works correctly on all endpoints

### System Quality
- Backend remains stateless (no runtime memory leaks)
- Database queries are efficient and properly indexed
- MCP tools are reliable and handle edge cases
- System passes end-to-end integration tests
- All code follows spec-driven development process

## Governance

### Amendment Process
This constitution can only be amended through:
1. Explicit user request for constitutional change
2. Running `/sp.constitution` command with updated principles
3. Version increment following semantic versioning rules
4. Propagation of changes to dependent templates

### Versioning Policy
- **MAJOR**: Architectural changes, principle removals, incompatible changes
- **MINOR**: New principles added, expanded guidance
- **PATCH**: Clarifications, wording improvements, typo fixes

### Compliance Review
All development activities MUST comply with this constitution:
- Specs MUST align with architectural principles
- Plans MUST enforce stateless, agent-driven design
- Tasks MUST implement MCP tool interactions only
- Code reviews MUST verify constitutional compliance

### Traceability Requirements
- Every feature MUST trace to a spec requirement
- Every implementation MUST follow spec → plan → tasks workflow
- Every MCP tool MUST be documented and tested
- Every agent behavior MUST be specified and validated

**Version**: 2.0.0 | **Ratified**: 2026-01-12 | **Last Amended**: 2026-02-27
