<template>
  <div class="logs-content">
    <div class="logs-header">
      <div>
        <h2>审计日志</h2>
        <p class="subtext">记录登录、预测、审批与修改操作</p>
      </div>
      <div class="header-actions">
        <button class="ghost-btn" @click="refresh">刷新</button>
        <button class="back-btn" @click="emit('back')">← 返回</button>
      </div>
    </div>

    <div class="section-block">
      <div v-if="auditLogs.length === 0" class="empty-state">暂无日志</div>
      <div v-else class="log-list">
        <div v-for="log in auditLogs" :key="log.id" class="log-item">
          <div class="log-main">
            <strong>{{ log.action }}</strong>
            <span>{{ log.moduleName }}</span>
            <p>{{ log.detail }}</p>
          </div>
          <div class="log-meta">
            <span>{{ log.actor }}</span>
            <span>{{ formatDate(log.createdAt) }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useWorkflowStore } from '../stores/workflowStore'

const emit = defineEmits<{ back: [] }>()
const workflowStore = useWorkflowStore()
const auditLogs = computed(() => workflowStore.auditLogs)

onMounted(() => {
  workflowStore.loadAuditLogs().catch(console.error)
})

function refresh(): void {
  workflowStore.loadAuditLogs().catch(console.error)
}

function formatDate(date?: string): string {
  if (!date) return '-'
  return new Date(date).toLocaleString('zh-CN')
}
</script>

<style scoped>
.logs-content { padding: 30px; }
.logs-header { display:flex; justify-content:space-between; align-items:center; margin-bottom: 20px; }
.subtext { color:#777; margin-top:6px; }
.header-actions { display:flex; gap:10px; }
.back-btn, .ghost-btn { border:none; cursor:pointer; border-radius:8px; padding:8px 12px; }
.section-block { background:#fff; border-radius:12px; box-shadow:0 2px 8px rgba(0,0,0,.08); padding:16px; }
.log-list { display:flex; flex-direction:column; gap:12px; }
.log-item { display:flex; justify-content:space-between; gap:12px; padding:12px 0; border-bottom:1px solid #eee; }
.log-main span { margin-left: 10px; color:#666; font-size:12px; }
.log-main p { margin-top:6px; color:#555; }
.log-meta { display:flex; flex-direction:column; align-items:flex-end; color:#666; font-size:12px; }
.empty-state { color:#888; text-align:center; padding:20px; }
</style>