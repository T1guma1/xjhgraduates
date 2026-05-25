# Copilot Custom Instructions for Task Manager

## Code Style & Conventions

### Vue Components
- Use `<script setup lang="ts">` syntax for all components
- Organize props, emits, reactive state, then methods
- Use TypeScript interfaces for all prop types
- Include JSDoc comments for complex logic
- Use descriptive variable names

### TypeScript
- Enable strict mode in tsconfig.json
- Define interfaces for all data models
- Use meaningful type names matching domain concepts
- Avoid using `any` type
- Use union types for variants instead of strings

### Styling
- Use scoped CSS with `<style scoped>`
- Follow BEM-like naming for class selectors
- Use CSS custom properties for theming
- Maintain consistent spacing and alignment

## Development Workflow

### When Adding Features
1. Start by updating the Pinia store (taskStore.ts) for any new state
2. Create or update components to use the new state
3. Add TypeScript types/interfaces
4. Test in development server
5. Ensure all changes compile without TypeScript errors

### Code Review Checklist
- All code is properly typed with TypeScript
- Components are reusable and focused
- State management follows Pinia patterns
- Styles use scoped CSS
- No console errors or warnings
- Features are tested in development

## Pinia Store Patterns

```typescript
// Always define types for store state
interface Task {
  id: string;
  title: string;
  completed: boolean;
  priority?: 'low' | 'medium' | 'high';
  createdAt: Date;
}

// Use defineStore with type-safe state, getters, and actions
defineStore('tasks', {
  state: () => ({
    tasks: [] as Task[]
  }),
  getters: {
    // Derived state
    completedCount: (state) => state.tasks.filter(t => t.completed).length
  },
  actions: {
    // Mutations and side effects
    addTask(task: Task) {
      this.tasks.push(task);
      this.persistTasks();
    }
  }
})
```

## Testing & Debugging
- Use VS Code's debugging with Vue DevTools
- Check console for TypeScript compilation errors
- Verify local storage persistence in DevTools
- Test responsive design at different breakpoints

## Performance Considerations
- Use `computed()` for derived state in components
- Avoid unnecessary re-renders with proper reactivity
- Keep component trees shallow
- Lazy load components if needed for large apps

## Accessibility Guidelines
- Use semantic HTML elements
- Add ARIA labels for interactive elements
- Ensure keyboard navigation support
- Maintain sufficient color contrast
- Test with screen readers

## Documentation Requirements
- Add JSDoc comments to complex functions
- Include component prop documentation
- Document any custom hooks or utilities
- Keep README.md updated with current features
