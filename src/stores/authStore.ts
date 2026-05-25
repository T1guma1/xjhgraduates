import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export interface User {
  id: string
  username: string
  email: string
  role: 'admin' | 'analyst' | 'approver'
}

const API_BASE = 'http://localhost:8000'

export const useAuthStore = defineStore('auth', () => {
  const currentUser = ref<User | null>(loadUserFromStorage())
  const isAuthenticated = computed(() => !!currentUser.value)

  async function login(username: string, password: string): Promise<boolean> {
    try {
      const response = await fetch(`${API_BASE}/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
      })

      if (!response.ok) {
        return false
      }

      const data = await response.json()
      const user: User = data.user
      currentUser.value = user
      saveUserToStorage(user)
      return true
    } catch (error) {
      console.error('login failed', error)
      return false
    }
  }

  async function register(username: string, email: string, password: string): Promise<boolean> {
    try {
      const response = await fetch(`${API_BASE}/auth/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, email, password })
      })

      if (!response.ok) {
        return false
      }

      const data = await response.json()
      const user: User = data.user
      currentUser.value = user
      saveUserToStorage(user)
      return true
    } catch (error) {
      console.error('register failed', error)
      return false
    }
  }

  function logout(): void {
    currentUser.value = null
    localStorage.removeItem('currentUser')
  }

  function saveUserToStorage(user: User): void {
    localStorage.setItem('currentUser', JSON.stringify(user))
  }

  function loadUserFromStorage(): User | null {
    try {
      const stored = localStorage.getItem('currentUser')
      return stored ? JSON.parse(stored) : null
    } catch (error) {
      console.error('Failed to load user from storage:', error)
      return null
    }
  }

  return {
    currentUser,
    isAuthenticated,
    login,
    register,
    logout
  }
})
