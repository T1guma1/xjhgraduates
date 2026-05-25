# Task Manager Application - Copilot Instructions

## Project Overview
This is a Vue.js 3 + TypeScript task management web application built with Vite. The application allows users to:
- Add new tasks
- Delete tasks
- Mark tasks as completed
- Persist tasks in local storage

## Project Structure

```
.
├── src/
│   ├── components/         # Vue components
│   │   └── TaskList.vue   # Task list component
│   ├── stores/            # Pinia state management
│   │   └── taskStore.ts   # Task state store
│   ├── App.vue            # Main application component
│   ├── main.ts            # Application entry point
│   └── style.css          # Global styles
├── .github/
│   └── copilot-instructions.md  # This file
├── .copilot/
│   ├── instructions.md          # Custom Copilot instructions
│   └── agents.json              # Custom agent definitions
├── package.json           # Project dependencies
├── vite.config.ts        # Vite configuration
├── tsconfig.json         # TypeScript configuration
└── index.html            # HTML entry point
```

## Technology Stack
- **Frontend Framework**: Vue.js 3 (Composition API)
- **Language**: TypeScript
- **Build Tool**: Vite
- **State Management**: Pinia
- **Styling**: CSS 3

## Installation & Development

```bash
# Install dependencies
npm install

# Run development server (http://localhost:5173)
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

## Key Features

### Task Management
- **Add Task**: Input field to add new tasks with priority levels
- **Delete Task**: Remove tasks from the list
- **Complete Task**: Mark tasks as done with visual feedback
- **Persistence**: Tasks are automatically saved to browser local storage

### State Management
The application uses Pinia for centralized state management:
- Task list state
- Task CRUD operations
- Local storage persistence

## Code Guidelines

### Component Development
- Use Vue 3 Composition API with `<script setup>`
- Define types for all props and emits
- Keep components focused and reusable
- Use scoped styles for component-specific CSS

### TypeScript Usage
- Maintain strict type checking
- Define interfaces for all data structures
- Use `ref()` and `computed()` from Vue Composition API
- Avoid `any` types

### State Management
- Use Pinia stores for shared state
- Actions for mutations and side effects
- Getters for derived state
- Auto-persistence to local storage

## Debugging & Development

### Development Server
```bash
npm run dev
```
The app will be available at `http://localhost:5173`

### Type Checking
```bash
npm run type-check
```
Verify TypeScript compilation

### Building for Production
```bash
npm run build
```
Creates optimized production build in `dist/` directory

## Future Enhancements
- Task categories/tags
- Due dates and reminders
- Task filtering and sorting
- Dark mode support
- Backend API integration
- Task sharing and collaboration
