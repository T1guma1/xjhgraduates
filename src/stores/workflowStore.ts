import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { Prediction } from './predictionStore'

const API_BASE = 'http://localhost:8000'

export interface ApprovalRecord {
  id: number
  predictionId: string
  customerId: string
  customerName: string
  loanAmount: number
  riskScore: number
  riskLevel: 'low' | 'medium' | 'high'
  status: 'pending' | 'approved' | 'rejected' | 'manual_review'
  recommendation: string
  reviewer?: string | null
  reviewComment?: string
  createdBy?: string
  createdAt?: string
  reviewedAt?: string | null
}

export interface AuditLogRecord {
  id: number
  actor: string
  moduleName: string
  action: string
  detail: string
  createdAt?: string
}

export interface RiskAlertRecord {
  id: number
  approvalId?: number | null
  customerName: string
  riskScore: number
  riskLevel: 'low' | 'medium' | 'high'
  alertType: string
  status: 'open' | 'resolved'
  message: string
  createdAt?: string
  resolvedAt?: string | null
}

export const useWorkflowStore = defineStore('workflow', () => {
  const approvals = ref<ApprovalRecord[]>([])
  const auditLogs = ref<AuditLogRecord[]>([])
  const riskAlerts = ref<RiskAlertRecord[]>([])

  const pendingApprovalCount = computed(() => approvals.value.filter(item => item.status === 'pending').length)
  const openAlertCount = computed(() => riskAlerts.value.filter(item => item.status === 'open').length)

  async function requestJson(path: string, options?: RequestInit): Promise<any> {
    const response = await fetch(`${API_BASE}${path}`, {
      headers: { 'Content-Type': 'application/json' },
      ...options
    })
    if (!response.ok) {
      const detail = await response.text()
      throw new Error(detail || `Request failed: ${response.status}`)
    }
    return await response.json()
  }

  async function loadApprovals(): Promise<void> {
    const data = await requestJson('/workflow/approvals')
    approvals.value = data.items || []
  }

  async function loadAuditLogs(): Promise<void> {
    const data = await requestJson('/workflow/audit-logs?limit=200')
    auditLogs.value = data.items || []
  }

  async function loadRiskAlerts(): Promise<void> {
    const data = await requestJson('/workflow/risk-alerts')
    riskAlerts.value = data.items || []
  }

  async function refreshAll(): Promise<void> {
    await Promise.all([loadApprovals(), loadAuditLogs(), loadRiskAlerts()])
  }

  async function createApprovalFromPrediction(prediction: Prediction, createdBy: string): Promise<ApprovalRecord> {
    const data = await requestJson('/workflow/approvals', {
      method: 'POST',
      body: JSON.stringify({
        predictionId: prediction.id,
        customerId: prediction.customerId,
        customerName: prediction.customerName,
        loanAmount: prediction.loanAmount,
        riskScore: Math.round(prediction.riskScore),
        riskLevel: prediction.riskLevel,
        createdBy
      })
    })
    await refreshAll()
    return data.approval as ApprovalRecord
  }

  async function reviewApproval(approvalId: number, status: 'approved' | 'rejected' | 'manual_review', reviewer: string, reviewComment = ''): Promise<void> {
    await requestJson(`/workflow/approvals/${approvalId}`, {
      method: 'PATCH',
      body: JSON.stringify({ status, reviewer, reviewComment })
    })
    await refreshAll()
  }

  async function logAction(actor: string, moduleName: string, action: string, detail = ''): Promise<void> {
    await requestJson('/workflow/audit-logs', {
      method: 'POST',
      body: JSON.stringify({ actor, moduleName, action, detail })
    })
    await loadAuditLogs()
  }

  return {
    approvals,
    auditLogs,
    riskAlerts,
    pendingApprovalCount,
    openAlertCount,
    loadApprovals,
    loadAuditLogs,
    loadRiskAlerts,
    refreshAll,
    createApprovalFromPrediction,
    reviewApproval,
    logAction
  }
})