<template>
  <div class="dashboard-content">
    <div class="dashboard-header">
      <div>
        <h2>仪表板</h2>
        <p class="header-subtitle">欢迎回来，{{ currentUser?.username }}！</p>
      </div>
      <button @click="emit('logout')" class="logout-btn">
        ✕ 退出登录
      </button>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-icon total">📋</div>
        <div class="stat-info">
          <p class="stat-label">总预测数</p>
          <p class="stat-value">{{ predictions.length }}</p>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon customers">👥</div>
        <div class="stat-info">
          <p class="stat-label">客户总数</p>
          <p class="stat-value">{{ customers.length }}</p>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon average">📊</div>
        <div class="stat-info">
          <p class="stat-label">平均风险分数</p>
          <p class="stat-value">{{ averageRiskScore }}</p>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon amount">💰</div>
        <div class="stat-info">
          <p class="stat-label">预测贷款总额</p>
          <p class="stat-value">¥{{ formatCurrency(predictedLoanAmount) }}</p>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon average">✅</div>
        <div class="stat-info">
          <p class="stat-label">待审批</p>
          <p class="stat-value">{{ pendingApprovalCount }}</p>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon amount">⚠️</div>
        <div class="stat-info">
          <p class="stat-label">开放预警</p>
          <p class="stat-value">{{ openAlertCount }}</p>
        </div>
      </div>
    </div>

    <!-- 风险分布和最近预测 -->
    <div class="content-grid">
      <div class="chart-container">
        <h3>风险等级分布</h3>
        <div class="risk-distribution">
          <div class="risk-item">
            <div class="risk-badge low">低风险</div>
            <div class="risk-stat">
              <span class="count">{{ riskDistribution.low }}</span>
              <span class="percentage">{{ getRiskPercentage('low') }}%</span>
            </div>
          </div>
          <div class="risk-item">
            <div class="risk-badge medium">中风险</div>
            <div class="risk-stat">
              <span class="count">{{ riskDistribution.medium }}</span>
              <span class="percentage">{{ getRiskPercentage('medium') }}%</span>
            </div>
          </div>
          <div class="risk-item">
            <div class="risk-badge high">高风险</div>
            <div class="risk-stat">
              <span class="count">{{ riskDistribution.high }}</span>
              <span class="percentage">{{ getRiskPercentage('high') }}%</span>
            </div>
          </div>
        </div>
      </div>

      <div class="recent-predictions">
        <h3>最近预测</h3>
        <div v-if="predictions.length === 0" class="empty-state">
          <p>暂无预测记录</p>
        </div>
        <div v-else class="predictions-list">
          <div
            v-for="prediction in predictions.slice(0, 5)"
            :key="prediction.id"
            class="prediction-item"
          >
            <div class="prediction-main">
              <p class="customer-name">{{ prediction.customerName }}</p>
              <p class="prediction-time">
                {{ formatDate(prediction.predictedAt) }}
              </p>
            </div>
            <div class="prediction-risk" :class="`risk-${prediction.riskLevel}`">
              {{ prediction.riskScore }}
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="content-grid workflow-grid">
      <div class="recent-predictions">
        <h3>待审批记录</h3>
        <div v-if="pendingApprovals.length === 0" class="empty-state">
          <p>暂无待审批单</p>
        </div>
        <div v-else class="predictions-list">
          <div v-for="item in pendingApprovals.slice(0, 5)" :key="item.id" class="prediction-item">
            <div class="prediction-main">
              <p class="customer-name">{{ item.customerName }}</p>
              <p class="prediction-time">{{ item.recommendation }}</p>
            </div>
            <div class="prediction-risk" :class="`risk-${item.riskLevel}`">
              {{ item.riskScore }}
            </div>
          </div>
        </div>
      </div>

      <div class="recent-predictions">
        <h3>高风险预警</h3>
        <div v-if="openAlerts.length === 0" class="empty-state">
          <p>暂无开放预警</p>
        </div>
        <div v-else class="predictions-list">
          <div v-for="alert in openAlerts.slice(0, 5)" :key="alert.id" class="prediction-item">
            <div class="prediction-main">
              <p class="customer-name">{{ alert.customerName }}</p>
              <p class="prediction-time">{{ alert.message }}</p>
            </div>
            <div class="prediction-risk" :class="`risk-${alert.riskLevel}`">
              {{ alert.riskScore }}
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 快速操作 -->
    <div class="quick-actions">
      <h3>快速操作</h3>
      <div class="action-buttons">
        <button @click="emit('navigate', 'predict')" class="action-btn predict-btn">
          <span class="icon">🎯</span>
          <span>新建预测</span>
        </button>
        <button @click="emit('navigate', 'customers')" class="action-btn customers-btn">
          <span class="icon">👥</span>
          <span>客户管理</span>
        </button>
        <button @click="emit('navigate', 'records')" class="action-btn records-btn">
          <span class="icon">📋</span>
          <span>预测记录</span>
        </button>
        <button @click="emit('navigate', 'analytics')" class="action-btn analytics-btn">
          <span class="icon">📊</span>
          <span>数据分析</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useAuthStore } from '../stores/authStore'
import { useCustomerStore } from '../stores/customerStore'
import { usePredictionStore } from '../stores/predictionStore'
import { useWorkflowStore } from '../stores/workflowStore'

const emit = defineEmits<{
  logout: []
  navigate: [page: string]
}>()

const authStore = useAuthStore()
const customerStore = useCustomerStore()
const predictionStore = usePredictionStore()
const workflowStore = useWorkflowStore()

const currentUser = computed(() => authStore.currentUser)
const customers = computed(() => customerStore.customers)
const predictions = computed(() => predictionStore.predictions)
const riskDistribution = computed(() => predictionStore.riskDistribution)
const averageRiskScore = computed(() => predictionStore.averageRiskScore)
const predictedLoanAmount = computed(() => predictionStore.predictedLoanAmount)
const pendingApprovalCount = computed(() => workflowStore.pendingApprovalCount)
const openAlertCount = computed(() => workflowStore.openAlertCount)
const pendingApprovals = computed(() => workflowStore.approvals.filter(item => item.status === 'pending'))
const openAlerts = computed(() => workflowStore.riskAlerts.filter(item => item.status === 'open'))

workflowStore.refreshAll().catch(() => {
  // 后端暂不可用时，仪表板仍可展示本地预测数据
})

function formatCurrency(amount: number): string {
  return (amount / 10000).toFixed(2) + 'w'
}

function formatDate(date: Date): string {
  return new Date(date).toLocaleDateString('zh-CN', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

function getRiskPercentage(level: string): number {
  const total = predictions.value.length
  if (total === 0) return 0
  const count = predictions.value.filter(p => p.riskLevel === level).length
  return Math.round((count / total) * 100)
}
</script>

<style scoped>
.dashboard-content {
  padding: 30px;
  animation: fadeIn 0.3s ease-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.dashboard-header h2 {
  margin: 0;
  font-size: 28px;
  color: #333;
}

.header-subtitle {
  margin: 5px 0 0 0;
  color: #999;
  font-size: 14px;
}

.logout-btn {
  padding: 10px 20px;
  background: #f44336;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.3s;
}

.logout-btn:hover {
  background: #da190b;
  transform: translateY(-2px);
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.stat-card {
  display: flex;
  gap: 15px;
  padding: 20px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  transition: all 0.3s;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.12);
}

.stat-icon {
  width: 50px;
  height: 50px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
}

.stat-icon.total {
  background: #e3f2fd;
}

.stat-icon.customers {
  background: #f3e5f5;
}

.stat-icon.average {
  background: #e8f5e9;
}

.stat-icon.amount {
  background: #fff3e0;
}

.stat-info {
  flex: 1;
}

.stat-label {
  margin: 0;
  font-size: 12px;
  color: #999;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.stat-value {
  margin: 5px 0 0 0;
  font-size: 24px;
  font-weight: 700;
  color: #333;
}

.content-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  margin-bottom: 30px;
}

.workflow-grid {
  margin-top: -10px;
}

.chart-container,
.recent-predictions {
  background: white;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.chart-container h3,
.recent-predictions h3,
.quick-actions h3 {
  margin: 0 0 20px 0;
  font-size: 18px;
  color: #333;
}

.risk-distribution {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.risk-item {
  display: flex;
  align-items: center;
  gap: 15px;
}

.risk-badge {
  padding: 6px 12px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 600;
  min-width: 60px;
  text-align: center;
  color: white;
}

.risk-badge.low {
  background: #4caf50;
}

.risk-badge.medium {
  background: #ff9800;
}

.risk-badge.high {
  background: #f44336;
}

.risk-stat {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 10px;
}

.risk-stat .count {
  font-size: 20px;
  font-weight: 700;
  color: #333;
}

.risk-stat .percentage {
  font-size: 12px;
  color: #999;
}

.empty-state {
  text-align: center;
  padding: 40px 20px;
  color: #999;
}

.predictions-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  max-height: 300px;
  overflow-y: auto;
}

.prediction-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px;
  background: #f9f9f9;
  border-radius: 8px;
  transition: all 0.3s;
}

.prediction-item:hover {
  background: #f0f0f0;
}

.prediction-main {
  flex: 1;
}

.customer-name {
  margin: 0;
  font-weight: 600;
  color: #333;
}

.prediction-time {
  margin: 4px 0 0 0;
  font-size: 12px;
  color: #999;
}

.prediction-risk {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  color: white;
  font-size: 14px;
}

.prediction-risk.risk-low {
  background: #4caf50;
}

.prediction-risk.risk-medium {
  background: #ff9800;
}

.prediction-risk.risk-high {
  background: #f44336;
}

.quick-actions {
  background: white;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.action-buttons {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 15px;
}

.action-btn {
  padding: 15px;
  border: 2px solid #e0e0e0;
  border-radius: 10px;
  background: white;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  transition: all 0.3s;
  font-size: 14px;
  font-weight: 600;
}

.action-btn .icon {
  font-size: 24px;
}

.action-btn:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.12);
}

.action-btn.predict-btn:hover {
  border-color: #667eea;
  color: #667eea;
}

.action-btn.customers-btn:hover {
  border-color: #764ba2;
  color: #764ba2;
}

.action-btn.records-btn:hover {
  border-color: #4caf50;
  color: #4caf50;
}

.action-btn.analytics-btn:hover {
  border-color: #ff9800;
  color: #ff9800;
}

@media (max-width: 768px) {
  .content-grid {
    grid-template-columns: 1fr;
  }

  .action-buttons {
    grid-template-columns: repeat(2, 1fr);
  }

  .dashboard-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 15px;
  }
}
</style>
