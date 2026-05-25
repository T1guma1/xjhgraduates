<script setup lang="ts">
import { ref, computed } from 'vue'
import { useAuthStore } from './stores/authStore'
import AuthForm from './components/AuthForm.vue'
import Dashboard from './components/Dashboard.vue'
import PredictionForm from './components/PredictionForm.vue'
import PredictionRecords from './components/PredictionRecords.vue'
import CustomerManagement from './components/CustomerManagement.vue'
import Analytics from './components/Analytics.vue'
import ApprovalCenter from './components/ApprovalCenter.vue'
import AuditLogs from './components/AuditLogs.vue'
import NewsCenter from './components/NewsCenter.vue'

const authStore = useAuthStore()

const currentPage = ref('dashboard')
const activePredictionCustomerId = ref('')

const isAuthenticated = computed(() => authStore.isAuthenticated)
const currentUser = computed(() => authStore.currentUser)

const navMenu = computed(() => {
  const items = [
    { id: 'dashboard', label: '仪表板', icon: '📊' },
    { id: 'predict', label: '风险预测', icon: '🎯' },
    { id: 'customers', label: '客户管理', icon: '👥' },
    { id: 'records', label: '预测记录', icon: '📋' },
    { id: 'approvals', label: '审批中心', icon: '✅' },
    { id: 'analytics', label: '数据分析', icon: '📈' },
    { id: 'news', label: '新闻中心', icon: '📰' }
  ]

  if (currentUser.value?.role === 'admin') {
    items.push({ id: 'audit', label: '审计日志', icon: '🧾' })
  }

  return items
})

const getUserInitial = computed(() => {
  return currentUser.value?.username.charAt(0).toUpperCase() || 'U'
})

function handleLogout(): void {
  authStore.logout()
}

function predictCustomerHandler(customerId: string): void {
  activePredictionCustomerId.value = customerId
  currentPage.value = 'predict'
}

function goToPredictPage(): void {
  activePredictionCustomerId.value = ''
  currentPage.value = 'predict'
}
</script>

<template>
  <div id="app">
    <AuthForm v-if="!isAuthenticated" />
    <template v-else>
      <div class="app-layout">
        <nav class="sidebar">
          <div class="logo-section">
            <div class="logo-icon">📊</div>
            <h1>LRP系统</h1>
          </div>
          <div class="nav-menu">
            <button
              v-for="item in navMenu"
              :key="item.id"
              @click="item.id === 'predict' ? goToPredictPage() : currentPage = item.id"
              :class="['nav-item', { active: currentPage === item.id }]"
            >
              <span class="nav-icon">{{ item.icon }}</span>
              <span class="nav-label">{{ item.label }}</span>
            </button>
          </div>
          <div class="user-section">
            <div class="user-info">
              <div class="user-avatar">{{ getUserInitial }}</div>
              <div class="user-details">
                <p class="user-name">{{ currentUser?.username }}</p>
                <p class="user-role">{{ currentUser?.role === 'admin' ? '管理员' : '分析师' }}</p>
              </div>
            </div>
          </div>
        </nav>
        <main class="main-content">
          <Dashboard
            v-if="currentPage === 'dashboard'"
            @logout="handleLogout"
            @navigate="currentPage = $event"
          />
          <PredictionForm
            v-if="currentPage === 'predict'"
            :customer-id="activePredictionCustomerId"
            @back="currentPage = 'dashboard'"
          />
          <PredictionRecords
            v-if="currentPage === 'records'"
            @back="currentPage = 'dashboard'"
          />
          <CustomerManagement
            v-if="currentPage === 'customers'"
            @back="currentPage = 'dashboard'"
            @predictCustomer="predictCustomerHandler"
          />
          <Analytics
            v-if="currentPage === 'analytics'"
            @back="currentPage = 'dashboard'"
          />
          <ApprovalCenter
            v-if="currentPage === 'approvals'"
            @back="currentPage = 'dashboard'"
          />
          <AuditLogs
            v-if="currentPage === 'audit'"
            @back="currentPage = 'dashboard'"
          />
          <NewsCenter
            v-if="currentPage === 'news'"
            @back="currentPage = 'dashboard'"
          />
        </main>
      </div>
    </template>
  </div>
</template>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html,
body,
#app {
  width: 100%;
  height: 100%;
}

#app {
  background: #f5f5f5;
}

.app-layout {
  display: flex;
  height: 100vh;
}

.sidebar {
  width: 250px;
  background: linear-gradient(180deg, #2c3e50 0%, #34495e 100%);
  color: white;
  display: flex;
  flex-direction: column;
  box-shadow: 2px 0 8px rgba(0, 0, 0, 0.15);
  overflow-y: auto;
}

.logo-section {
  display: flex;
  align-items: center;
  gap: 15px;
  padding: 25px 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.logo-icon {
  font-size: 32px;
}

.logo-section h1 {
  font-size: 18px;
  margin: 0;
  font-weight: 700;
  letter-spacing: 0.5px;
}

.nav-menu {
  flex: 1;
  padding: 20px 0;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 15px;
  width: 100%;
  padding: 15px 20px;
  background: transparent;
  color: rgba(255, 255, 255, 0.7);
  border: none;
  cursor: pointer;
  font-size: 15px;
  transition: all 0.3s;
  border-left: 4px solid transparent;
  font-weight: 500;
}

.nav-item:hover {
  background: rgba(255, 255, 255, 0.1);
  color: white;
}

.nav-item.active {
  background: rgba(102, 126, 234, 0.2);
  color: #667eea;
  border-left-color: #667eea;
}

.nav-icon {
  font-size: 20px;
}

.nav-label {
  flex: 1;
  text-align: left;
}

.user-section {
  padding: 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.user-info {
  display: flex;
  gap: 12px;
  align-items: center;
}

.user-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 16px;
}

.user-details {
  flex: 1;
  overflow: hidden;
}

.user-name {
  margin: 0;
  font-size: 14px;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.user-role {
  margin: 2px 0 0 0;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.6);
}

.main-content {
  flex: 1;
  overflow-y: auto;
  background: linear-gradient(135deg, #f5f5f5 0%, #f9f9f9 100%);
}

::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
}

::-webkit-scrollbar-thumb {
  background: #888;
  border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
  background: #555;
}

@media (max-width: 768px) {
  .app-layout {
    flex-direction: column;
  }

  .sidebar {
    width: 100%;
    height: auto;
    flex-direction: row;
    padding: 10px;
  }

  .logo-section {
    padding: 10px 15px;
    gap: 10px;
  }

  .logo-section h1 {
    font-size: 14px;
  }

  .nav-menu {
    display: flex;
    gap: 5px;
    padding: 0;
    flex: 1;
    overflow-x: auto;
  }

  .nav-item {
    padding: 10px 12px;
    font-size: 12px;
    gap: 5px;
    min-width: fit-content;
    border-bottom: 3px solid transparent;
    border-left: none;
  }

  .nav-item.active {
    border-bottom-color: #667eea;
    border-left: none;
  }

  .user-section {
    padding: 10px;
    border-top: none;
    border-left: 1px solid rgba(255, 255, 255, 0.1);
  }

  .nav-label {
    display: none;
  }

  .main-content {
    overflow-x: hidden;
  }
}
</style>
