# Task Manager Application

A modern, fully-featured task management web application built with **Vue.js 3**, **TypeScript**, **Vite**, and **Pinia**.

## 🎯 Features

- ✅ **Add Tasks** - Create new tasks with priority levels (Low, Medium, High)
- ✅ **Delete Tasks** - Remove tasks from your list
- ✅ **Mark as Complete** - Check off completed tasks
- ✅ **Priority Management** - Set and adjust task priorities
- ✅ **Persistent Storage** - Tasks are automatically saved to browser local storage
- ✅ **Task Statistics** - View total, completed, and pending task counts
- ✅ **Clear Completed** - Quickly remove all completed tasks
- ✅ **Responsive Design** - Works seamlessly on desktop and mobile devices

## 🚀 Quick Start

### Prerequisites
- Node.js (v16+)
- npm or yarn

### Installation

```bash
# Install dependencies
npm install

# Start development server
npm run dev
```

The application will be available at `http://localhost:5173`

### Build for Production

```bash
# Create optimized production build
npm run build

# Preview production build
npm run preview
```

## 📁 Project Structure

```
src/
├── components/
│   └── TaskList.vue          # Main task list component
├── stores/
│   └── taskStore.ts          # Pinia state management store
├── App.vue                   # Root application component
├── main.ts                   # Application entry point
└── style.css                 # Global styles

.github/
└── copilot-instructions.md   # Copilot customization guide

.copilot/
├── instructions.md           # Custom instructions for developers
└── agents.json              # Custom agent definitions
```

## 🏗️ Technology Stack

| Technology | Purpose | Version |
|-----------|---------|---------|
| Vue.js | Frontend framework | 3.x |
| TypeScript | Type-safe JavaScript | 5.x |
| Vite | Build tool & dev server | 8.x |
| Pinia | State management | Latest |
| CSS 3 | Styling | Native |

## 💾 State Management

The application uses **Pinia** for centralized state management:

### Store: `taskStore.ts`

**State:**
- `tasks` - Array of task objects

**Getters:**
- `completedCount` - Number of completed tasks
- `pendingCount` - Number of pending tasks
- `sortedTasks` - Tasks sorted by priority

**Actions:**
- `addTask(title, priority)` - Add a new task
- `deleteTask(id)` - Remove a task
- `toggleTask(id)` - Mark task as complete/incomplete
- `updateTaskPriority(id, priority)` - Change task priority
- `clearCompleted()` - Remove all completed tasks

### Task Interface

```typescript
interface Task {
  id: string
  title: string
  completed: boolean
  priority: 'low' | 'medium' | 'high'
  createdAt: Date
}
```

## 🎨 Component Architecture

### TaskList Component

The main component that handles:
- Task input form with priority selector
- Task list rendering
- Task completion toggle
- Task deletion
- Statistics display

**Props:** None (uses Pinia store directly)

**Features:**
- Two-way binding with form inputs
- Form validation
- Event handlers for task operations
- Responsive layout

## 🔄 Data Persistence

Tasks are automatically persisted to browser's `localStorage` under the key `tasks`. The store:
- Saves tasks after every modification
- Loads tasks from storage on app initialization
- Handles serialization/deserialization of dates

## 🎯 Usage Examples

### Adding a Task
1. Enter task title in the input field
2. Select priority level (Low, Medium, High)
3. Click "Add Task" or press Enter

### Completing a Task
- Click the checkbox next to the task to mark it as complete
- Completed tasks appear with strikethrough text

### Deleting a Task
- Click the "✕" button on the right side of the task

### Managing Completed Tasks
- View the count of completed tasks in the statistics section
- Click "Clear Completed" to remove all completed tasks at once

## 📝 Development Guidelines

### Vue 3 Composition API
All components use `<script setup>` syntax for cleaner, more maintainable code.

### TypeScript
- Strict type checking enabled
- All props and store state are properly typed
- Interfaces defined for data structures

### Styling
- Component-scoped CSS to avoid conflicts
- CSS custom properties for theming
- Mobile-first responsive design

## 🧪 Type Checking

Run TypeScript type checking:

```bash
npm run type-check
```

## 📚 Customization Guide

For detailed Copilot customization instructions, see [`.github/copilot-instructions.md`](.github/copilot-instructions.md)

For custom development agent definitions, see [`.copilot/agents.json`](.copilot/agents.json)

## 🚧 Future Enhancements

- [ ] Task categories/tags
- [ ] Due dates and reminders
- [ ] Task filtering and sorting options
- [ ] Dark mode support
- [ ] Backend API integration
- [ ] Task sharing and collaboration
- [ ] Recurring tasks
- [ ] Task notes and descriptions

## 📄 License

This project is open source and available under the MIT License.
# xjhgraduate
