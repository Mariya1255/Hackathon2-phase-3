# Frontend - Todo & AI Chat Application

This is a Next.js-based frontend application that provides a modern, responsive interface for task management with an AI-powered chat assistant.

## Technologies Used

- **Next.js 15+** - React framework with App Router
- **React 18+** - UI library
- **TypeScript** - Type-safe JavaScript
- **Tailwind CSS** - Utility-first CSS framework
- **Better Auth** - Authentication solution
- **OpenAI ChatKit** - Chat UI components (optional)

## Project Structure

```
frontend/
├── src/
│   ├── app/                    # Next.js App Router pages
│   │   ├── auth/              # Authentication pages (signin, signup)
│   │   ├── dashboard/         # Dashboard layout and pages
│   │   │   └── tasks/         # Traditional task management UI
│   │   ├── chat/              # AI Chat interface (NEW)
│   │   ├── layout.tsx         # Root layout
│   │   └── page.tsx           # Landing page
│   ├── components/            # React components
│   │   ├── Auth/              # Authentication components
│   │   ├── TodoList/          # Todo list components
│   │   ├── TodoForm/          # Todo form components
│   │   ├── ChatInterface.tsx  # AI Chat component (NEW)
│   │   └── ProtectedRoute.tsx # Route protection
│   ├── contexts/              # React contexts
│   ├── lib/                   # Utility functions
│   │   └── api-client.ts      # API client with chat support
│   └── services/              # API services
├── public/                    # Static assets
├── package.json              # Dependencies
└── README.md                 # This file
```

## Features

### Traditional Task Management
- **User Authentication**: Secure signup and signin with JWT tokens
- **Task CRUD**: Create, read, update, and delete tasks
- **Task Status**: Track tasks as pending, in progress, or complete
- **Task Priority**: Set priority levels (low, medium, high)
- **Due Dates**: Assign due dates to tasks
- **User Isolation**: Each user sees only their own tasks

### AI Chat Assistant (NEW)
- **Natural Language Interface**: Manage tasks through conversational AI
- **Context Awareness**: AI remembers previous messages in the conversation
- **Multi-turn Conversations**: Continue conversations across page reloads
- **Tool Call Transparency**: See what actions the AI takes on your behalf
- **Real-time Updates**: Instant feedback on task operations

## Getting Started

### Prerequisites

- Node.js 18+ or 20+
- npm or yarn
- Backend API running (see backend README)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   # or
   yarn install
   ```

3. **Configure environment variables**

   Create a `.env.local` file in the frontend root:
   ```env
   NEXT_PUBLIC_API_URL=http://localhost:8000
   ```

4. **Start the development server**
   ```bash
   npm run dev
   # or
   yarn dev
   ```

5. **Open your browser**

   Navigate to `http://localhost:3000`

## Using the AI Chat Assistant

### Accessing the Chat

1. Sign in to your account
2. Navigate to the dashboard
3. Click on "AI Chat" in the sidebar navigation
4. Start chatting with your AI assistant

### Example Commands

**Adding Tasks:**
- "Add a task to buy groceries tomorrow"
- "Create a high priority task to finish the report by Friday"
- "Remind me to call mom"

**Viewing Tasks:**
- "Show me my tasks"
- "What do I need to do today?"
- "List all high priority tasks"
- "What's due this week?"

**Completing Tasks:**
- "Mark buy groceries as done"
- "I finished the report"
- "Complete the first task"

**Updating Tasks:**
- "Change the due date of 'finish report' to next Monday"
- "Make the groceries task high priority"
- "Rename task 1 to 'Buy organic groceries'"

**Deleting Tasks:**
- "Delete the buy milk task"
- "Remove all completed tasks"

**Filtering & Searching:**
- "Show me tasks with 'report' in the title"
- "What's overdue?"
- "List pending tasks"

### Chat Features

**Conversation Persistence:**
- Your conversations are saved automatically
- Reload the page and continue where you left off
- The AI remembers context from previous messages

**Tool Call Transparency:**
- See exactly what actions the AI performs
- Each message shows the tools called and their parameters
- Understand how your natural language is translated to actions

**Error Handling:**
- Clear error messages if something goes wrong
- Friendly responses for invalid requests
- Suggestions for correcting mistakes

## Available Routes

- `/` - Landing page
- `/signin` - Sign in page
- `/signup` - Sign up page
- `/dashboard` - Dashboard (redirects to /dashboard/tasks)
- `/dashboard/tasks` - Traditional task management UI
- `/chat` - AI Chat Assistant (NEW)
- `/dashboard/analytics` - Analytics page (coming soon)

## API Integration

The frontend communicates with the backend API through the `api-client.ts` module:

```typescript
import { sendChatMessage } from '@/lib/api-client';

// Send a chat message
const response = await sendChatMessage(
  userId,
  "Add a task to buy groceries",
  conversationId // optional, for continuing conversations
);

console.log(response.conversation_id); // UUID
console.log(response.response);        // AI's response text
console.log(response.tool_calls);      // Actions taken
```

## Development

### Running Tests

```bash
npm test
# or
yarn test
```

### Building for Production

```bash
npm run build
# or
yarn build
```

### Starting Production Server

```bash
npm start
# or
yarn start
```

## Troubleshooting

### Common Issues

1. **"Failed to fetch" errors**
   - Verify the backend API is running at the URL specified in `.env.local`
   - Check CORS configuration in the backend

2. **Authentication errors**
   - Clear localStorage and sign in again
   - Verify JWT token is being sent in API requests

3. **Chat not responding**
   - Check browser console for errors
   - Verify OpenAI API key is configured in backend
   - Ensure MCP tools are registered correctly

4. **Conversation not persisting**
   - Check that conversation_id is being stored
   - Verify database connection in backend

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Test thoroughly
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## License

[Your License Here]
