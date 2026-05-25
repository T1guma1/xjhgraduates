import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export interface Task {
  id: string
  title: string
  completed: boolean
  priority: 'low' | 'medium' | 'high'
  createdAt: Date
}

const STORAGE_KEY = 'tasks'

export const useTaskStore = defineStore('tasks', () => {
  // State
  const tasks = ref<Task[]>(loadTasksFromStorage())

  // Getters
  const completedCount = computed(() => 
    tasks.value.filter(task => task.completed).length
  )

  const pendingCount = computed(() =>
    tasks.value.filter(task => !task.completed).length
  )

  const sortedTasks = computed(() =>
    [...tasks.value].sort((a, b) => {
      const priorityOrder = { high: 3, medium: 2, low: 1 }
      return priorityOrder[b.priority] - priorityOrder[a.priority]
    })
  )

  // Actions
  function addTask(title: string, priority: 'low' | 'medium' | 'high' = 'medium'): Task {
    const task: Task = {
      id: generateId(),
      title,
      completed: false,
      priority,
      createdAt: new Date()
    }
    tasks.value.push(task)
    persistTasks()
    return task
  }

  function deleteTask(id: string): void {
    tasks.value = tasks.value.filter(task => task.id !== id)
    persistTasks()
  }

  function toggleTask(id: string): void {
    const task = tasks.value.find(task => task.id === id)
    if (task) {
      task.completed = !task.completed
      persistTasks()
    }
  }

  function updateTaskPriority(id: string, priority: 'low' | 'medium' | 'high'): void {
    const task = tasks.value.find(task => task.id === id)
    if (task) {
      task.priority = priority
      persistTasks()
    }
  }

  function clearCompleted(): void {
    tasks.value = tasks.value.filter(task => !task.completed)
    persistTasks()
  }

  // Utility functions
  function persistTasks(): void {
    const serialized = JSON.stringify(tasks.value.map(task => ({
      ...task,
      createdAt: task.createdAt.toISOString()
    })))
    localStorage.setItem(STORAGE_KEY, serialized)
  }

  function loadTasksFromStorage(): Task[] {
    try {
      const stored = localStorage.getItem(STORAGE_KEY)
      if (!stored) return []
      const parsed = JSON.parse(stored)
      return parsed.map((task: any) => ({
        ...task,
        createdAt: new Date(task.createdAt)
      }))
    } catch (error) {
      console.error('Failed to load tasks from storage:', error)
      return []
    }
  }

  function generateId(): string {
    return `task_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`
  }

  return {
    // State
    tasks,
    // Getters
    completedCount,
    pendingCount,
    sortedTasks,
    // Actions
    addTask,
    deleteTask,
    toggleTask,
    updateTaskPriority,
    clearCompleted
  }
})
