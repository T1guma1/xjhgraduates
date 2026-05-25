<template>
  <div class="approval-content">
    <div class="approval-header">
      <div>
        <h2>审批中心</h2>
        <p class="subtext">贷款审批流、风险预警和人工复核</p>
      </div>
      <button class="back-btn" @click="emit('back')">← 返回</button>
    </div>

    <div class="summary-grid">
      <div class="summary-card">
        <span class="summary-label">待审批</span>
        <strong>{{ workflowStore.pendingApprovalCount }}</strong>
      </div>
      <div class="summary-card warning">
        <span class="summary-label">开放预警</span>
        <strong>{{ workflowStore.openAlertCount }}</strong>
      </div>
      <div class="summary-card">
        <span class="summary-label">总审批单</span>
        <strong>{{ approvals.length }}</strong>
      </div>
    </div>

    <section class="section-block">
      <div class="section-header">
        <h3>风险预警</h3>
        <button class="ghost-btn" @click="workflowStore.loadRiskAlerts()">刷新</button>
      </div>
      <div v-if="riskAlerts.length === 0" class="empty-state">暂无预警</div>
      <div v-else class="alert-list">
        <div v-for="alert in riskAlerts.slice(0, 8)" :key="alert.id" class="alert-item" :class="`alert-${alert.riskLevel}`">
          <div>
            <div class="alert-title">{{ alert.customerName }}</div>
            <div class="alert-desc">{{ alert.message }}</div>
          </div>
          <div class="alert-meta">
            <span>{{ alert.riskScore }}</span>
            <span>{{ formatDate(alert.createdAt) }}</span>
          </div>
        </div>
      </div>
    </section>

    <section class="section-block">
      <div class="section-header">
        <h3>审批记录</h3>
        <select v-model="statusFilter" class="filter-select">
          <option value="">全部</option>
          <option value="pending">待审批</option>
          <option value="approved">已通过</option>
          <option value="rejected">已拒绝</option>
          <option value="manual_review">人工复核</option>
        </select>
      </div>

      <div class="approval-table">
        <div class="table-header">
          <span>客户</span>
          <span>风险</span>
          <span>建议</span>
          <span>状态</span>
          <span>操作</span>
        </div>
        <div v-for="approval in filteredApprovals" :key="approval.id" class="table-row">
          <span>{{ approval.customerName }}</span>
          <span>{{ approval.riskScore }} / {{ getRiskLabel(approval.riskLevel) }}</span>
          <span>{{ approval.recommendation }}</span>
          <span>
            <em :class="['status-pill', approval.status]">{{ getStatusLabel(approval.status) }}</em>
          </span>
          <span class="actions">
            <template v-if="isReviewer && approval.status === 'pending'">
              <button class="mini-btn success" @click="review(approval.id, 'approved')">通过</button>
              <button class="mini-btn danger" @click="review(approval.id, 'rejected')">拒绝</button>
              <button class="mini-btn" @click="review(approval.id, 'manual_review')">复核</button>
            </template>
            <span v-else class="muted">{{ approval.reviewer || '系统' }}</span>
          </span>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useAuthStore } from '../stores/authStore'
import { useWorkflowStore } from '../stores/workflowStore'

const emit = defineEmits<{ back: [] }>()

const authStore = useAuthStore()
const workflowStore = useWorkflowStore()

const statusFilter = ref('')
const isReviewer = computed(() => {
  const r = authStore.currentUser?.role
  return r === 'admin' || r === 'approver'
})

const approvals = computed(() => workflowStore.approvals)
const riskAlerts = computed(() => workflowStore.riskAlerts)

const filteredApprovals = computed(() => {
  if (!statusFilter.value) return approvals.value
  return approvals.value.filter(item => item.status === statusFilter.value)
})

onMounted(() => {
  workflowStore.refreshAll().catch(console.error)
})

async function review(id: number, status: 'approved' | 'rejected' | 'manual_review'): Promise<void> {
  const reviewer = authStore.currentUser?.username || 'system'
  await workflowStore.reviewApproval(id, status, reviewer, status === 'manual_review' ? '进入人工复核' : '')
}

function formatDate(date?: string): string {
  if (!date) return '-'
  return new Date(date).toLocaleString('zh-CN')
}

function getRiskLabel(level: string): string {
  return ({ low: '低风险', medium: '中风险', high: '高风险' } as Record<string, string>)[level] || level
}

function getStatusLabel(status: string): string {
  return ({ pending: '待审批', approved: '已通过', rejected: '已拒绝', manual_review: '人工复核' } as Record<string, string>)[status] || status
}
</script>

<style scoped>
.approval-content { padding: 30px; }
.approval-header { display:flex; justify-content:space-between; align-items:center; margin-bottom: 20px; }
.subtext { color:#777; margin-top:6px; }
.back-btn, .ghost-btn, .mini-btn { border:none; cursor:pointer; border-radius:8px; padding:8px 12px; }
.summary-grid { display:grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 20px; }
.summary-card { background:#fff; padding:16px; border-radius:12px; box-shadow:0 2px 8px rgba(0,0,0,.08); display:flex; justify-content:space-between; }
.summary-card.warning { background:#fff7e6; }
.section-block { background:#fff; border-radius:12px; box-shadow:0 2px 8px rgba(0,0,0,.08); padding:16px; margin-bottom:18px; }
.section-header { display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; }
.filter-select { padding:8px 10px; border:1px solid #ddd; border-radius:8px; }
.alert-list { display:flex; flex-direction:column; gap:10px; }
.alert-item { display:flex; justify-content:space-between; gap: 12px; padding:12px; border-radius:10px; background:#f7f7f7; }
.alert-high { border-left:4px solid #f44336; }
.alert-medium { border-left:4px solid #ff9800; }
.alert-low { border-left:4px solid #4caf50; }
.alert-title { font-weight:700; }
.alert-desc, .muted { color:#666; font-size:13px; }
.alert-meta { display:flex; flex-direction:column; align-items:flex-end; color:#666; font-size:12px; }
.approval-table { display:flex; flex-direction:column; gap:10px; }
.table-header, .table-row { display:grid; grid-template-columns: 1.2fr .9fr 1fr .8fr 1.2fr; gap: 10px; align-items:center; }
.table-header { font-weight:700; color:#555; padding: 8px 0; }
.table-row { padding:12px 0; border-top:1px solid #eee; }
.status-pill { padding:4px 8px; border-radius:999px; font-style:normal; }
.status-pill.pending { background:#fff3cd; color:#8a6d3b; }
.status-pill.approved { background:#d1e7dd; color:#0f5132; }
.status-pill.rejected { background:#f8d7da; color:#842029; }
.status-pill.manual_review { background:#e2e3ff; color:#3730a3; }
.actions { display:flex; gap:8px; flex-wrap:wrap; }
.mini-btn.success { background:#4caf50; color:#fff; }
.mini-btn.danger { background:#f44336; color:#fff; }
.empty-state { color:#888; text-align:center; padding:20px; }
@media (max-width: 768px) { .summary-grid, .table-header, .table-row { grid-template-columns: 1fr; } }
</style>