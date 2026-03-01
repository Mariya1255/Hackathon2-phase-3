# Tasks: AI Todo Chatbot

**Input**: Design documents from `/specs/001-ai-todo-chatbot/`
**Prerequisites**: plan.md (incremental approach), spec.md (7 user stories), data-model.md, contracts/chat-api.yaml

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Backend**: `backend/src/`
- **Frontend**: `frontend/src/`
- **Tests**: `backend/tests/`, `frontend/tests/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Install new dependencies and prepare environment

- [x] T001 Install OpenAI SDK in backend/requirements.txt (add openai>=1.0.0)
- [x] T002 Install MCP SDK in backend/requirements.txt (add mcp-sdk>=0.1.0)
- [x] T003 [P] Install ChatKit UI in frontend/package.json (add @openai/chatkit)
- [x] T004 [P] Add OPENAI_API_KEY to backend/.env file
- [x] T005 [P] Create backend/src/mcp/ directory structure
- [x] T006 [P] Create backend/src/agent/ directory structure

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Database Schema Extension

- [x] T007 Add due_date field to Task model in backend/src/models/task.py
- [x] T008 Add priority field to Task model in backend/src/models/task.py
- [x] T009 Update TaskStatus enum to use 'complete' instead of 'completed' in backend/src/models/task.py
- [x] T010 [P] Create Conversation model in backend/src/models/conversation.py
- [x] T011 [P] Create Message model in backend/src/models/message.py
- [x] T012 Create Alembic migration for chat support in backend/alembic/versions/
- [x] T013 Run migration: alembic upgrade head

### MCP Server Foundation

- [x] T014 Create MCP server setup in backend/src/mcp/server.py
- [x] T015 [P] Create backend/src/mcp/tools/ directory with __init__.py
- [x] T016 Define MCP tool base structure with user_id validation

### Agent Foundation

- [x] T017 Create agent orchestrator in backend/src/agent/orchestrator.py
- [x] T018 Configure OpenAI client with API key
- [x] T019 Implement conversation history loading from database
- [x] T020 Register MCP tools with agent

### Chat API Foundation

- [x] T021 Create chat router in backend/src/api/chat.py
- [x] T022 Implement POST /api/{user_id}/chat endpoint skeleton
- [x] T023 Add chat router to backend/src/main.py
- [x] T024 Add user_id path parameter validation
- [x] T025 Integrate existing auth middleware for chat endpoint

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Add Tasks via Natural Language (Priority: P1) 🎯 MVP

**Goal**: Users can create tasks by typing natural language commands like "Add a task to buy groceries tomorrow"

**Independent Test**: Send message "Add a task to buy groceries" → verify task created in database with correct title

### Implementation for User Story 1

- [x] T026 [US1] Implement add_task MCP tool in backend/src/mcp/tools/add_task.py
- [x] T027 [US1] Add title extraction logic in add_task tool
- [x] T028 [US1] Add due_date parsing from natural language in add_task tool
- [x] T029 [US1] Add priority extraction from natural language in add_task tool
- [x] T030 [US1] Add user_id validation in add_task tool
- [x] T031 [US1] Register add_task tool with MCP server in backend/src/mcp/server.py
- [x] T032 [US1] Add agent prompt for task creation intent in backend/src/agent/orchestrator.py
- [x] T033 [US1] Implement message saving after task creation in backend/src/api/chat.py
- [x] T034 [US1] Add confirmation response generation in agent
- [x] T035 [US1] Handle multiple tasks in single message (e.g., "buy milk, eggs, bread")

**Checkpoint**: At this point, users can add tasks via chat. Test: "Add a task to buy groceries" should create task.

---

## Phase 4: User Story 2 - View and List Tasks (Priority: P1)

**Goal**: Users can see their tasks by asking "Show me my tasks" or "What do I need to do today?"

**Independent Test**: Create 5 tasks → send message "Show me my tasks" → verify all 5 tasks displayed in response

### Implementation for User Story 2

- [x] T036 [US2] Implement list_tasks MCP tool in backend/src/mcp/tools/list_tasks.py
- [x] T037 [US2] Add status filter parameter to list_tasks tool
- [x] T038 [US2] Add date-based filtering (today, this week) to list_tasks tool
- [x] T039 [US2] Add user_id validation in list_tasks tool
- [x] T040 [US2] Register list_tasks tool with MCP server in backend/src/mcp/server.py
- [x] T041 [US2] Add agent prompt for list intent in backend/src/agent/orchestrator.py
- [x] T042 [US2] Format task list for readable display in agent response
- [x] T043 [US2] Handle empty task list case with friendly message

**Checkpoint**: Users can view tasks via chat. Test: "Show me my tasks" should list all tasks.

---

## Phase 5: User Story 3 - Mark Tasks Complete (Priority: P1)

**Goal**: Users can mark tasks complete by saying "Mark buy groceries as done" or "I finished the report"

**Independent Test**: Create task "buy groceries" → send "Mark buy groceries as done" → verify task status = complete

### Implementation for User Story 3

- [x] T044 [US3] Implement complete_task MCP tool in backend/src/mcp/tools/complete_task.py
- [x] T045 [US3] Add task_id lookup by title in complete_task tool
- [x] T046 [US3] Add task_id lookup by position (e.g., "first task") in complete_task tool
- [x] T047 [US3] Add user_id validation in complete_task tool
- [x] T048 [US3] Register complete_task tool with MCP server in backend/src/mcp/server.py
- [x] T049 [US3] Add agent prompt for completion intent in backend/src/agent/orchestrator.py
- [x] T050 [US3] Add confirmation response after task completion
- [x] T051 [US3] Handle task not found error gracefully

**Checkpoint**: Users can complete tasks via chat. Test: "Mark task 1 as done" should update status.

---

## Phase 6: User Story 4 - Update and Modify Tasks (Priority: P2)

**Goal**: Users can update task details like "Change the due date of 'finish report' to next Monday"

**Independent Test**: Create task "finish report" → send "Move the report deadline to next Monday" → verify due_date updated

### Implementation for User Story 4

- [x] T052 [US4] Implement update_task MCP tool in backend/src/mcp/tools/update_task.py
- [x] T053 [US4] Add task_id lookup by title in update_task tool
- [x] T054 [US4] Add title update logic in update_task tool
- [x] T055 [US4] Add due_date update logic with natural language parsing in update_task tool
- [x] T056 [US4] Add priority update logic in update_task tool
- [x] T057 [US4] Add description update logic in update_task tool
- [x] T058 [US4] Add user_id validation in update_task tool
- [x] T059 [US4] Register update_task tool with MCP server in backend/src/mcp/server.py
- [x] T060 [US4] Add agent prompt for update intent in backend/src/agent/orchestrator.py
- [x] T061 [US4] Add confirmation response after task update

**Checkpoint**: Users can update tasks via chat. Test: "Rename task 1 to 'new title'" should update title.

---

## Phase 7: User Story 5 - Delete Tasks (Priority: P2)

**Goal**: Users can delete tasks by saying "Delete the buy milk task" or "Remove all completed tasks"

**Independent Test**: Create task "buy milk" → send "Delete the buy milk task" → verify task removed from database

### Implementation for User Story 5

- [x] T062 [US5] Implement delete_task MCP tool in backend/src/mcp/tools/delete_task.py
- [x] T063 [US5] Add task_id lookup by title in delete_task tool
- [x] T064 [US5] Add bulk delete for completed tasks in delete_task tool
- [x] T065 [US5] Add user_id validation in delete_task tool
- [x] T066 [US5] Register delete_task tool with MCP server in backend/src/mcp/server.py
- [x] T067 [US5] Add agent prompt for delete intent in backend/src/agent/orchestrator.py
- [x] T068 [US5] Add confirmation response after task deletion
- [x] T069 [US5] Handle task not found error gracefully

**Checkpoint**: Users can delete tasks via chat. Test: "Delete task 1" should remove task.

---

## Phase 8: User Story 7 - Maintain Conversation Context (Priority: P2)

**Goal**: Users can refer to previous messages like "Mark the first one complete" after asking "Show my tasks"

**Independent Test**: Send "Show my tasks" → send "Mark the first one complete" → verify agent uses context to identify task

### Implementation for User Story 7

- [x] T070 [US7] Implement conversation context tracking in backend/src/agent/orchestrator.py
- [x] T071 [US7] Load last 20 messages from database for context
- [x] T072 [US7] Pass conversation history to agent with each request
- [x] T073 [US7] Add agent prompt for context-aware responses
- [x] T074 [US7] Handle pronoun resolution (it, that, the first one)
- [x] T075 [US7] Update conversation updated_at timestamp on each message

**Checkpoint**: Agent maintains context across messages. Test multi-turn conversation.

---

## Phase 9: User Story 6 - Search and Filter Tasks (Priority: P3)

**Goal**: Users can filter tasks like "Show me tasks with 'report' in the title" or "What's due this week?"

**Independent Test**: Create 20 tasks → send "Show me tasks with 'report' in the title" → verify only matching tasks returned

### Implementation for User Story 6

- [x] T076 [US6] Add keyword search parameter to list_tasks tool in backend/src/mcp/tools/list_tasks.py
- [x] T077 [US6] Add priority filter parameter to list_tasks tool
- [x] T078 [US6] Add date range filtering (this week, overdue) to list_tasks tool
- [x] T079 [US6] Update agent prompt for filter intent in backend/src/agent/orchestrator.py
- [x] T080 [US6] Add filter combination logic (single criterion per MVP)

**Checkpoint**: Users can filter tasks via chat. Test: "Show high priority tasks" should filter correctly.

---

## Phase 10: Frontend Chat UI

**Purpose**: Build chat interface for users to interact with the AI chatbot

**Dependencies**: Backend chat endpoint must be functional (Phases 3-9)

- [x] T081 [P] Create frontend/src/app/chat/page.tsx
- [x] T082 [P] Create ChatInterface component in frontend/src/components/ChatInterface.tsx
- [ ] T083 [P] Install and configure ChatKit UI components
- [x] T084 Add chat API client method in frontend/src/lib/api-client.ts
- [x] T085 Implement message sending in ChatInterface component
- [x] T086 Implement message display with role (user/assistant)
- [x] T087 Add tool_calls display for transparency
- [x] T088 Add conversation_id state management
- [x] T089 Implement conversation persistence (store conversation_id)
- [x] T090 Add loading state during API calls
- [x] T091 Add error handling for failed requests
- [x] T092 Add navigation link to chat page in dashboard layout
- [x] T093 Style chat interface with Tailwind CSS

**Checkpoint**: Users can access chat UI at /chat and send messages to backend.

---

## Phase 11: Integration Testing

**Purpose**: Verify all user stories work end-to-end

- [ ] T094 Test US1: Add task via chat → verify in database
- [ ] T095 Test US2: List tasks via chat → verify all tasks shown
- [ ] T096 Test US3: Complete task via chat → verify status updated
- [ ] T097 Test US4: Update task via chat → verify changes saved
- [ ] T098 Test US5: Delete task via chat → verify task removed
- [ ] T099 Test US6: Filter tasks via chat → verify correct results
- [ ] T100 Test US7: Multi-turn conversation → verify context maintained
- [ ] T101 Test user isolation → verify users can't access other users' tasks
- [ ] T102 Test conversation persistence → reload page and resume chat
- [ ] T103 Test error handling → invalid requests return friendly errors
- [ ] T104 Test performance → API response < 3s, tool execution < 2s

---

## Phase 12: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T105 [P] Update backend README.md with chat feature documentation
- [x] T106 [P] Update frontend README.md with chat UI usage
- [ ] T107 [P] Add API documentation for chat endpoint
- [ ] T108 [P] Add MCP tools documentation
- [x] T109 Add error logging for agent failures
- [x] T110 Add performance monitoring for chat endpoint
- [x] T111 Optimize conversation history loading (limit to 50 messages)
- [ ] T112 Add rate limiting for chat endpoint (10 req/min per user)
- [ ] T113 Run quickstart.md validation
- [ ] T114 Verify existing task UI still works at /dashboard/tasks

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-9)**: All depend on Foundational phase completion
  - US1, US2, US3 (P1 stories) can proceed in parallel after Foundational
  - US4, US5, US7 (P2 stories) can proceed in parallel after Foundational
  - US6 (P3 story) can proceed after Foundational
- **Frontend UI (Phase 10)**: Depends on at least US1, US2, US3 being complete
- **Integration Testing (Phase 11)**: Depends on all user stories + frontend being complete
- **Polish (Phase 12)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational - No dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational - No dependencies on other stories
- **User Story 3 (P1)**: Can start after Foundational - No dependencies on other stories
- **User Story 4 (P2)**: Can start after Foundational - No dependencies on other stories
- **User Story 5 (P2)**: Can start after Foundational - No dependencies on other stories
- **User Story 6 (P3)**: Can start after Foundational - Extends US2 (list_tasks tool)
- **User Story 7 (P2)**: Can start after Foundational - No dependencies on other stories

### Within Each User Story

- MCP tool implementation before agent prompts
- Agent prompts before endpoint integration
- Core implementation before error handling
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks (T001-T006) can run in parallel
- Database models (T010, T011) can run in parallel
- MCP tool implementations for different stories can run in parallel
- Frontend components (T081-T083) can run in parallel
- Documentation tasks (T105-T108) can run in parallel
- Once Foundational phase completes, all P1 user stories (US1, US2, US3) can start in parallel

---

## Parallel Example: Foundational Phase

```bash
# Launch database models together:
Task: "Create Conversation model in backend/src/models/conversation.py"
Task: "Create Message model in backend/src/models/message.py"

# Launch MCP tool directory setup:
Task: "Create backend/src/mcp/tools/ directory with __init__.py"
```

## Parallel Example: P1 User Stories

```bash
# After Foundational phase completes, launch all P1 stories:
Task: "Implement add_task MCP tool in backend/src/mcp/tools/add_task.py" (US1)
Task: "Implement list_tasks MCP tool in backend/src/mcp/tools/list_tasks.py" (US2)
Task: "Implement complete_task MCP tool in backend/src/mcp/tools/complete_task.py" (US3)
```

---

## Implementation Strategy

### MVP First (User Stories 1, 2, 3 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1 (Add tasks)
4. Complete Phase 4: User Story 2 (List tasks)
5. Complete Phase 5: User Story 3 (Complete tasks)
6. Complete Phase 10: Frontend Chat UI (basic)
7. **STOP and VALIDATE**: Test US1, US2, US3 independently
8. Deploy/demo MVP

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add US1 + US2 + US3 → Test independently → Deploy/Demo (MVP!)
3. Add US4 (Update) → Test independently → Deploy/Demo
4. Add US5 (Delete) → Test independently → Deploy/Demo
5. Add US7 (Context) → Test independently → Deploy/Demo
6. Add US6 (Filter) → Test independently → Deploy/Demo
7. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (Add tasks)
   - Developer B: User Story 2 (List tasks)
   - Developer C: User Story 3 (Complete tasks)
3. Then:
   - Developer A: User Story 4 (Update tasks)
   - Developer B: User Story 5 (Delete tasks)
   - Developer C: User Story 7 (Context)
4. Finally:
   - Developer A: User Story 6 (Filter)
   - Developer B: Frontend Chat UI
   - Developer C: Integration Testing

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Existing task UI at /dashboard/tasks remains functional
- Both UIs (chat + traditional) use same Task table
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Total tasks: 114
- MVP scope: T001-T093 (Setup + Foundational + US1-US3 + Frontend)
