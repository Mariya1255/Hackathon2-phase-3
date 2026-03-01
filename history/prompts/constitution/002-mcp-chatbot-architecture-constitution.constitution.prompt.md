---
id: 002
title: Update constitution for MCP chatbot architecture
stage: constitution
date: 2026-02-27
surface: agent
model: claude-sonnet-4-6
feature: none
branch: unknown
user: user
command: /sp.constitution
labels: ["constitution", "architecture", "mcp", "ai-chatbot", "major-version"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
  - README.md
tests:
  - N/A
---

## Prompt

Build an AI chatbot that manages todos via natural language using MCP architecture. System must be fully agent-driven (no manual logic handling).

Architecture Rules

Stateless FastAPI backend

Conversation state stored in DB

Agents interact only through MCP tools

MCP tools perform DB operations

Server holds no runtime memory between requests

Tech Stack

Frontend: ChatKit UI

Backend: FastAPI + SQLModel

AI: OpenAI Agents SDK

MCP: Official MCP SDK

DB: Neon PostgreSQL

Auth: Better Auth

Chat Endpoint
POST /api/{user_id}/chat

Input:

conversation_id (optional)

message (required)

Output:

conversation_id

response

tool_calls

MCP Tools (Required)

add_task(user_id, title, description?)

list_tasks(user_id, status?)

complete_task(user_id, task_id)

delete_task(user_id, task_id)

update_task(user_id, task_id, title?, description?)

Agent Behavior

Detect intent → call correct MCP tool

Always confirm actions

Handle errors gracefully

Ask clarification if task unclear

Conversation Flow

Receive mess

## Response snapshot

Updated project constitution from v1.1.0 to v2.0.0 with complete architectural rewrite for MCP-based AI chatbot system.

Key changes:
- Replaced manual REST API principles with agent-driven MCP architecture
- Added 5 core principles: Agent-Driven Architecture, Stateless Backend, MCP Tool Contract, Conversation-Centric Design, Security and User Isolation
- Updated technology stack: ChatKit UI, OpenAI Agents SDK, Official MCP SDK
- Defined chat endpoint contract and 5 required MCP tools
- Established agent behavior requirements and conversation management standards
- Updated README.md to reflect new conversational AI architecture

Version bump rationale: MAJOR (2.0.0) due to fundamental architectural change from traditional REST API to agent-driven MCP architecture.

## Outcome

- ✅ Impact: Complete constitutional rewrite establishing MCP-based agent-driven architecture as the project foundation
- 🧪 Tests: N/A (constitutional document)
- 📁 Files: Updated constitution.md (v2.0.0) and README.md
- 🔁 Next prompts: Run `/sp.specify` to create feature specification for AI chatbot, then `/sp.plan` for implementation planning
- 🧠 Reflection: Major version bump appropriate given the fundamental shift from manual REST endpoints to pure agent-driven MCP tool interactions. All dependent templates flagged for review to ensure alignment with new architectural principles.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Validate MCP SDK integration patterns when creating implementation plan
