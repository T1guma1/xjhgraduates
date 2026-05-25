<template>
  <div class="task-list">
    <!-- Task input form -->
    <div class="task-input-section">
      <form @submit.prevent="handleAddTask" class="task-input-form">
        <input
          v-model="newTaskTitle"
          type="text"
          placeholder="Add a new task..."
          class="task-input"
          maxlength="100"
        />
        <select v-model="newTaskPriority" class="priority-select">
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
        </select>
        <button type="submit" class="add-button" :disabled="!newTaskTitle.trim()">
          Add Task
        </button>
      </form>
    </div>

    <!-- Task stats -->
    <div class="task-stats">
      <span class="stat">Total: {{ store.tasks.length }}</span>
      <span class="stat">Completed: {{ store.completedCount }}</span>
      <span class="stat">Pending: {{ store.pendingCount }}</span>
    </div>

    <!-- Task list -->
    <div class="tasks-container">
      <div v-if="store.tasks.length === 0" class="empty-state">
        <p>No tasks yet. Add one to get started!</p>
      </div>
      <div v-else class="tasks-list">
        <div
          v-for="task in store.sortedTasks"
          :key="task.id"
          class="task-item"
          :class="{ completed: task.completed }"
        >
          <input
            type="checkbox"
            :checked="task.completed"
            @change="() => store.toggleTask(task.id)"
            class="task-checkbox"
          />
          <div class="task-content">
            <span class="task-title">{{ task.title }}</span>
            <span class="task-priority" :class="`priority-${task.priority}`">
              {{ task.priority }}
            </span>
          </div>
          <button
            @click="() => store.deleteTask(task.id)"
            class="delete-button"
            aria-label="Delete task"
          >
            ✕
          </button>
        </div>
      </div>
    </div>

    <!-- Clear completed button -->
    <div v-if="store.completedCount > 0" class="action-footer">
      <button @click="store.clearCompleted" class="clear-button">
        Clear Completed ({{ store.completedCount }})
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useTaskStore } from '../stores/taskStore'

const store = useTaskStore()
const newTaskTitle = ref('')
const newTaskPriority = ref<'low' | 'medium' | 'high'>('medium')

function handleAddTask(): void {
  if (newTaskTitle.value.trim()) {
    store.addTask(newTaskTitle.value.trim(), newTaskPriority.value)
    newTaskTitle.value = ''
    newTaskPriority.value = 'medium'
  }
}
</script>

<style scoped>
.task-list {
  max-width: 600px;
  margin: 0 auto;
  padding: 20px;
}

.task-input-section {
  margin-bottom: 30px;
}

.task-input-form {
  display: flex;
  gap: 10px;
  margin-bottom: 15px;
}

.task-input {
  flex: 1;
  padding: 10px 15px;
  font-size: 16px;
  border: 2px solid #e0e0e0;
  border-radius: 4px;
  transition: border-color 0.2s;
}

.task-input:focus {
  outline: none;
  border-color: #4CAF50;
}

.priority-select {
  padding: 10px 12px;
  font-size: 14px;
  border: 2px solid #e0e0e0;
  border-radius: 4px;
  cursor: pointer;
  background-color: white;
}

.add-button {
  padding: 10px 20px;
  background-color: #4CAF50;
  color: white;
  border: none;
  border-radius: 4px;
  font-size: 16px;
  cursor: pointer;
  transition: background-color 0.2s;
}

.add-button:hover:not(:disabled) {
  background-color: #45a049;
}

.add-button:disabled {
  background-color: #cccccc;
  cursor: not-allowed;
}

.task-stats {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
  padding: 15px;
  background-color: #f5f5f5;
  border-radius: 4px;
}

.stat {
  font-size: 14px;
  color: #666;
  font-weight: 600;
}

.tasks-container {
  min-height: 200px;
}

.empty-state {
  text-align: center;
  padding: 40px 20px;
  color: #999;
}

.tasks-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.task-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 15px;
  background-color: white;
  border: 1px solid #e0e0e0;
  border-radius: 4px;
  transition: all 0.2s;
}

.task-item:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.task-item.completed {
  background-color: #f9f9f9;
  opacity: 0.7;
}

.task-checkbox {
  width: 18px;
  height: 18px;
  cursor: pointer;
  flex-shrink: 0;
}

.task-content {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 10px;
}

.task-title {
  font-size: 16px;
  color: #333;
  word-break: break-word;
}

.task-item.completed .task-title {
  text-decoration: line-through;
  color: #999;
}

.task-priority {
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
  text-transform: uppercase;
  flex-shrink: 0;
}

.priority-low {
  background-color: #e8f5e9;
  color: #2e7d32;
}

.priority-medium {
  background-color: #fff3e0;
  color: #e65100;
}

.priority-high {
  background-color: #ffebee;
  color: #c62828;
}

.delete-button {
  padding: 6px 10px;
  background-color: #f44336;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 18px;
  transition: background-color 0.2s;
  flex-shrink: 0;
}

.delete-button:hover {
  background-color: #da190b;
}

.action-footer {
  margin-top: 20px;
  text-align: center;
}

.clear-button {
  padding: 10px 20px;
  background-color: #ff9800;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  transition: background-color 0.2s;
}

.clear-button:hover {
  background-color: #e68900;
}
</style>
