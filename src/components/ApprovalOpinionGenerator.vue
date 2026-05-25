<template>
  <div class="approval-opinion-container">
    <div class="header">
      <h2>AI审批意见生成</h2>
      <p class="subtitle">基于风险评分和客户画像，智能生成审批意见</p>
    </div>

    <!-- 客户信息输入表单 -->
    <div class="form-section">
      <h3>客户信息输入</h3>
      <form @submit.prevent="handleGenerateOpinion" class="opinion-form">
        <div class="form-row">
          <div class="form-group">
            <label>客户ID</label>
            <input 
              v-model="formData.customerId" 
              type="text" 
              placeholder="输入客户ID"
              required
            />
          </div>
          <div class="form-group">
            <label>客户名称</label>
            <input 
              v-model="formData.customerName" 
              type="text" 
              placeholder="输入客户名称"
              required
            />
          </div>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label>贷款金额 (元)</label>
            <input 
              v-model.number="formData.loanAmount" 
              type="number" 
              placeholder="输入贷款金额"
              min="0"
              step="1000"
              required
            />
          </div>
          <div class="form-group">
            <label>风险评分 (0-100)</label>
            <input 
              v-model.number="formData.riskScore" 
              type="number" 
              placeholder="输入风险评分"
              min="0"
              max="100"
              required
            />
          </div>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label>风险等级</label>
            <select v-model="formData.riskLevel" required>
              <option value="low">低风险</option>
              <option value="medium">中等风险</option>
              <option value="high">高风险</option>
            </select>
          </div>
          <div class="form-group">
            <label>风控策略</label>
            <input 
              v-model="formData.riskControlStrategy" 
              type="text" 
              placeholder="输入银行风控策略"
            />
          </div>
        </div>

        <!-- 客户画像信息 -->
        <div class="profile-section">
          <h4>客户画像信息</h4>
          <div class="profile-grid">
            <div class="profile-item">
              <label>年龄</label>
              <input 
                v-model.number="formData.customerProfile.age" 
                type="number" 
                placeholder="年龄"
              />
            </div>
            <div class="profile-item">
              <label>信用历史</label>
              <input 
                v-model="formData.customerProfile.credit_history" 
                type="text" 
                placeholder="信用历史"
              />
            </div>
            <div class="profile-item">
              <label>债务比率</label>
              <input 
                v-model.number="formData.customerProfile.debt_ratio" 
                type="number" 
                placeholder="债务比率"
                step="0.01"
              />
            </div>
            <div class="profile-item">
              <label>月收入</label>
              <input 
                v-model.number="formData.customerProfile.monthly_income" 
                type="number" 
                placeholder="月收入"
              />
            </div>
            <div class="profile-item">
              <label>开放信用额度</label>
              <input 
                v-model.number="formData.customerProfile.open_credit_lines" 
                type="number" 
                placeholder="开放信用额度"
              />
            </div>
            <div class="profile-item">
              <label>逾期次数</label>
              <input 
                v-model.number="formData.customerProfile.late_payment_times" 
                type="number" 
                placeholder="逾期次数"
              />
            </div>
            <div class="profile-item">
              <label>房产贷款数</label>
              <input 
                v-model.number="formData.customerProfile.real_estate_loans" 
                type="number" 
                placeholder="房产贷款数"
              />
            </div>
            <div class="profile-item">
              <label>工作年限</label>
              <input 
                v-model="formData.customerProfile.employment_length" 
                type="text" 
                placeholder="工作年限"
              />
            </div>
          </div>
        </div>

        <div class="button-group">
          <button 
            type="submit" 
            class="btn btn-primary"
            :disabled="isLoading"
          >
            {{ isLoading ? '生成中...' : '生成审批意见' }}
          </button>
          <button 
            type="reset" 
            class="btn btn-secondary"
            @click="resetForm"
          >
            重置表单
          </button>
        </div>
      </form>
    </div>

    <!-- 加载动画 -->
    <div v-if="isLoading" class="loading-section">
      <div class="spinner"></div>
      <p>正在生成审批意见，请稍候...</p>
    </div>

    <!-- 错误提示 -->
    <div v-if="errorMessage" class="error-alert">
      <span class="error-icon">⚠️</span>
      <span>{{ errorMessage }}</span>
      <button class="close-btn" @click="errorMessage = ''">×</button>
    </div>

    <!-- 审批意见展示 -->
    <div v-if="approvalOpinion" class="opinion-section">
      <div class="opinion-header">
        <h3>生成的审批意见</h3>
        <div class="opinion-metadata">
          <span class="metadata-item">
            <strong>客户：</strong>{{ approvalOpinion.customerName }}
          </span>
          <span class="metadata-item">
            <strong>风险评分：</strong>{{ approvalOpinion.riskScore }}
          </span>
          <span class="metadata-item">
            <strong>风险等级：</strong>
            <span :class="['risk-badge', `risk-${approvalOpinion.riskLevel}`]">
              {{ getRiskLevelLabel(approvalOpinion.riskLevel) }}
            </span>
          </span>
        </div>
      </div>

      <div class="opinion-content">
        <div class="opinion-text">
          {{ approvalOpinion.opinion }}
        </div>
      </div>

      <div class="opinion-actions">
        <button class="btn btn-success" @click="handleCopyOpinion">
          📋 复制意见
        </button>
        <button class="btn btn-info" @click="handleExportOpinion">
          💾 导出PDF
        </button>
        <button class="btn btn-warning" @click="handleClearOpinion">
          🗑️ 清空
        </button>
      </div>
    </div>

    <!-- 成功提示 -->
    <div v-if="successMessage" class="success-alert">
      <span class="success-icon">✓</span>
      <span>{{ successMessage }}</span>
      <button class="close-btn" @click="successMessage = ''">×</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'

interface CustomerProfile {
  age?: number
  credit_history?: string
  debt_ratio?: number
  monthly_income?: number
  open_credit_lines?: number
  late_payment_times?: number
  real_estate_loans?: number
  employment_length?: string
  [key: string]: any
}

interface ApprovalOpinion {
  message: string
  customerId: string
  customerName: string
  riskScore: number
  riskLevel: string
  opinion: string
  model: string
}

const API_BASE_URL = 'http://localhost:8000'

const formData = reactive({
  customerId: '',
  customerName: '',
  loanAmount: 0,
  riskScore: 0,
  riskLevel: 'medium',
  riskControlStrategy: '高风险客户需提供担保，中等风险客户可申请有条件批准',
  customerProfile: {
    age: undefined,
    credit_history: '',
    debt_ratio: undefined,
    monthly_income: undefined,
    open_credit_lines: undefined,
    late_payment_times: undefined,
    real_estate_loans: undefined,
    employment_length: ''
  } as CustomerProfile
})

const isLoading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')
const approvalOpinion = ref<ApprovalOpinion | null>(null)

const handleGenerateOpinion = async () => {
  // 重置消息
  errorMessage.value = ''
  successMessage.value = ''

  // 验证必填项
  if (!formData.customerId || !formData.customerName) {
    errorMessage.value = '请填写客户ID和客户名称'
    return
  }

  if (formData.loanAmount <= 0) {
    errorMessage.value = '请输入有效的贷款金额'
    return
  }

  if (formData.riskScore < 0 || formData.riskScore > 100) {
    errorMessage.value = '风险评分必须在0-100之间'
    return
  }

  isLoading.value = true

  try {
    // 过滤空值
    const profileData = Object.fromEntries(
      Object.entries(formData.customerProfile).filter(([_, v]) => v !== undefined && v !== '')
    )

    const payload = {
      customerId: formData.customerId,
      customerName: formData.customerName,
      loanAmount: formData.loanAmount,
      riskScore: formData.riskScore,
      riskLevel: formData.riskLevel,
      customerProfile: profileData,
      riskControlStrategy: formData.riskControlStrategy
    }

    const response = await fetch(`${API_BASE_URL}/workflow/generate-approval-opinion-sync`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(payload)
    })

    if (!response.ok) {
      throw new Error(`API request failed: ${response.statusText}`)
    }

    const data = await response.json()

    if (data.error) {
      errorMessage.value = data.error
    } else {
      approvalOpinion.value = data
      successMessage.value = '审批意见生成成功！'
    }
  } catch (error) {
    errorMessage.value = `生成审批意见失败: ${error instanceof Error ? error.message : String(error)}`
    console.error('Error:', error)
  } finally {
    isLoading.value = false
  }
}

const handleCopyOpinion = () => {
  if (!approvalOpinion.value) return

  const text = approvalOpinion.value.opinion
  navigator.clipboard.writeText(text).then(() => {
    successMessage.value = '意见已复制到剪贴板'
    setTimeout(() => {
      successMessage.value = ''
    }, 3000)
  }).catch(() => {
    errorMessage.value = '复制失败，请重试'
  })
}

const handleExportOpinion = () => {
  if (!approvalOpinion.value) return

  const content = `
审批意见报告
==================

生成时间：${new Date().toLocaleString('zh-CN')}

客户信息：
- 客户名称：${approvalOpinion.value.customerName}
- 客户ID：${approvalOpinion.value.customerId}
- 风险评分：${approvalOpinion.value.riskScore}
- 风险等级：${getRiskLevelLabel(approvalOpinion.value.riskLevel)}

审批意见：
${approvalOpinion.value.opinion}

==================
生成模型：${approvalOpinion.value.model}
  `

  const element = document.createElement('a')
  element.setAttribute('href', 'data:text/plain;charset=utf-8,' + encodeURIComponent(content))
  element.setAttribute('download', `approval_opinion_${approvalOpinion.value.customerId}.txt`)
  element.style.display = 'none'
  document.body.appendChild(element)
  element.click()
  document.body.removeChild(element)

  successMessage.value = '意见已导出为文本文件'
}

const handleClearOpinion = () => {
  approvalOpinion.value = null
  successMessage.value = ''
  errorMessage.value = ''
}

const resetForm = () => {
  formData.customerId = ''
  formData.customerName = ''
  formData.loanAmount = 0
  formData.riskScore = 0
  formData.riskLevel = 'medium'
  formData.riskControlStrategy = '高风险客户需提供担保，中等风险客户可申请有条件批准'
  formData.customerProfile = {
    age: undefined,
    credit_history: '',
    debt_ratio: undefined,
    monthly_income: undefined,
    open_credit_lines: undefined,
    late_payment_times: undefined,
    real_estate_loans: undefined,
    employment_length: ''
  }
  approvalOpinion.value = null
}

const getRiskLevelLabel = (level: string): string => {
  const labels: { [key: string]: string } = {
    low: '低风险',
    medium: '中等风险',
    high: '高风险'
  }
  return labels[level] || level
}
</script>

<style scoped>
.approval-opinion-container {
  max-width: 1000px;
  margin: 0 auto;
  padding: 20px;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
}

.header {
  text-align: center;
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 2px solid #e0e0e0;
}

.header h2 {
  margin: 0 0 10px 0;
  color: #333;
  font-size: 28px;
}

.subtitle {
  margin: 0;
  color: #666;
  font-size: 14px;
}

.form-section {
  background: #f9f9f9;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 20px;
}

.form-section h3 {
  margin-top: 0;
  color: #333;
  font-size: 18px;
}

.opinion-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 15px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.form-group label {
  font-weight: 600;
  color: #555;
  font-size: 14px;
}

.form-group input,
.form-group select {
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
  transition: border-color 0.3s;
}

.form-group input:focus,
.form-group select:focus {
  outline: none;
  border-color: #007bff;
  box-shadow: 0 0 0 3px rgba(0, 123, 255, 0.1);
}

.profile-section {
  background: white;
  padding: 15px;
  border-radius: 4px;
  border: 1px solid #ddd;
}

.profile-section h4 {
  margin-top: 0;
  color: #555;
}

.profile-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 15px;
}

.profile-item {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.profile-item label {
  font-weight: 500;
  color: #666;
  font-size: 13px;
}

.profile-item input {
  padding: 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 13px;
}

.button-group {
  display: flex;
  gap: 10px;
  justify-content: center;
}

.btn {
  padding: 10px 20px;
  border: none;
  border-radius: 4px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-primary {
  background: #007bff;
  color: white;
}

.btn-primary:hover:not(:disabled) {
  background: #0056b3;
}

.btn-primary:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.btn-secondary {
  background: #6c757d;
  color: white;
}

.btn-secondary:hover {
  background: #545b62;
}

.btn-success {
  background: #28a745;
  color: white;
}

.btn-success:hover {
  background: #218838;
}

.btn-info {
  background: #17a2b8;
  color: white;
}

.btn-info:hover {
  background: #138496;
}

.btn-warning {
  background: #ffc107;
  color: #333;
}

.btn-warning:hover {
  background: #e0a800;
}

.loading-section {
  text-align: center;
  padding: 40px;
  margin: 20px 0;
}

.spinner {
  border: 4px solid #f3f3f3;
  border-top: 4px solid #007bff;
  border-radius: 50%;
  width: 40px;
  height: 40px;
  animation: spin 1s linear infinite;
  margin: 0 auto 20px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.error-alert,
.success-alert {
  padding: 15px;
  border-radius: 4px;
  margin-bottom: 20px;
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
}

.error-alert {
  background: #f8d7da;
  border: 1px solid #f5c6cb;
  color: #721c24;
}

.error-icon {
  font-size: 18px;
}

.success-alert {
  background: #d4edda;
  border: 1px solid #c3e6cb;
  color: #155724;
}

.success-icon {
  font-size: 18px;
}

.close-btn {
  background: none;
  border: none;
  font-size: 20px;
  cursor: pointer;
  margin-left: auto;
  color: inherit;
}

.close-btn:hover {
  opacity: 0.7;
}

.opinion-section {
  background: white;
  border: 2px solid #ddd;
  border-radius: 8px;
  overflow: hidden;
  margin-top: 20px;
}

.opinion-header {
  background: #f9f9f9;
  border-bottom: 1px solid #e0e0e0;
  padding: 15px;
}

.opinion-header h3 {
  margin: 0 0 10px 0;
  color: #333;
}

.opinion-metadata {
  display: flex;
  gap: 20px;
  flex-wrap: wrap;
  font-size: 13px;
}

.metadata-item {
  color: #666;
}

.risk-badge {
  padding: 2px 8px;
  border-radius: 3px;
  font-weight: 600;
  font-size: 12px;
}

.risk-low {
  background: #d4edda;
  color: #155724;
}

.risk-medium {
  background: #fff3cd;
  color: #856404;
}

.risk-high {
  background: #f8d7da;
  color: #721c24;
}

.opinion-content {
  padding: 20px;
}

.opinion-text {
  color: #333;
  line-height: 1.8;
  white-space: pre-wrap;
  word-wrap: break-word;
  background: #fafafa;
  padding: 15px;
  border-radius: 4px;
  border-left: 4px solid #007bff;
  font-size: 14px;
}

.opinion-actions {
  display: flex;
  gap: 10px;
  padding: 15px;
  background: #f9f9f9;
  border-top: 1px solid #e0e0e0;
  justify-content: center;
}

@media (max-width: 768px) {
  .form-row {
    grid-template-columns: 1fr;
  }

  .profile-grid {
    grid-template-columns: 1fr;
  }

  .opinion-actions {
    flex-direction: column;
  }

  .button-group {
    flex-direction: column;
  }

  .btn {
    width: 100%;
  }
}
</style>
