<template>
  <div class="predict-content">
    <div class="predict-header">
      <h2>贷款风险预测</h2>
      <button @click="emit('back')" class="back-btn">← 返回</button>
    </div>

    <div class="predict-container">
      <div class="form-section">
        <h3>请输入贷款人信息</h3>
        <form @submit.prevent="handlePredict" class="predict-form">
          <!-- 客户选择 -->
          <div class="form-group">
            <label>选择客户或新建</label>
            <select v-model="selectedCustomerId" class="form-input">
              <option value="">-- 选择现有客户 --</option>
              <option
                v-for="customer in customers"
                :key="customer.id"
                :value="customer.id"
              >
                {{ customer.name }}
              </option>
            </select>
          </div>

          <div class="form-group">
            <label>选择预测算法</label>
            <select v-model="selectedModel" class="form-input">
              <option value="rf">随机森林</option>
              <option value="xgb">XGBoost</option>
            </select>
          </div>

          <div v-if="!selectedCustomerId" class="form-row">
            <div class="form-group">
              <label>姓名</label>
              <input
                v-model="formData.name"
                type="text"
                placeholder="请输入姓名"
                class="form-input"
              />
            </div>
            <div class="form-group">
              <label>电话</label>
              <input
                v-model="formData.phone"
                type="tel"
                placeholder="请输入电话"
                class="form-input"
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>贷款金额（元）</label>
              <input
                v-model.number="formData.loanAmount"
                type="number"
                placeholder="请输入贷款金额"
                class="form-input"
                required
              />
            </div>
            <div class="form-group">
              <label>无担保循环信用额度使用率</label>
              <input
                v-model.number="formData.RevolvingUtilizationOfUnsecuredLines"
                type="number"
                min="0"
                step="0.0001"
                placeholder="例如 0.35"
                class="form-input"
                required
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>年龄</label>
              <input
                v-model.number="formData.age"
                type="number"
                min="18"
                max="100"
                placeholder="请输入年龄"
                class="form-input"
                required
              />
            </div>
            <div class="form-group">
              <label>30-59天逾期次数</label>
              <input
                v-model.number="formData.NumberOfTime30_59DaysPastDueNotWorse"
                type="number"
                min="0"
                placeholder="请输入次数"
                class="form-input"
                required
              />
            </div>
            <div class="form-group">
              <label>债务比率 DebtRatio</label>
              <input
                v-model.number="formData.DebtRatio"
                type="number"
                min="0"
                step="0.0001"
                placeholder="例如 0.45"
                class="form-input"
                required
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>月收入 MonthlyIncome</label>
              <input
                v-model.number="formData.MonthlyIncome"
                type="number"
                min="0"
                placeholder="请输入月收入"
                class="form-input"
                required
              />
            </div>
            <div class="form-group">
              <label>信贷账户数量</label>
              <input
                v-model.number="formData.NumberOfOpenCreditLinesAndLoans"
                type="number"
                min="0"
                placeholder="请输入数量"
                class="form-input"
                required
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>90天以上逾期次数</label>
              <input
                v-model.number="formData.NumberOfTimes90DaysLate"
                type="number"
                min="0"
                placeholder="请输入次数"
                class="form-input"
                required
              />
            </div>
            <div class="form-group">
              <label>房产类贷款/授信条数</label>
              <input
                v-model.number="formData.NumberRealEstateLoansOrLines"
                type="number"
                min="0"
                placeholder="请输入条数"
                class="form-input"
                required
              />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>60-89天逾期次数</label>
              <input
                v-model.number="formData.NumberOfTime60_89DaysPastDueNotWorse"
                type="number"
                min="0"
                placeholder="请输入次数"
                class="form-input"
                required
              />
            </div>
            <div class="form-group">
              <label>抚养人数 NumberOfDependents</label>
              <input
                v-model.number="formData.NumberOfDependents"
                type="number"
                min="0"
                placeholder="请输入人数"
                class="form-input"
                required
              />
            </div>
          </div>

          <button type="submit" class="submit-btn" :disabled="!isFormValid">
            <span class="icon">🎯</span> 进行预测
          </button>
        </form>
      </div>

      <!-- 预测结果 -->
      <div v-if="predictionResult" class="result-section">
        <div class="result-card" :class="`risk-${predictionResult.riskLevel}`">
          <h3>预测结果</h3>
          <div class="result-risk-score">
            <div class="score-display">
              <div class="score-number">{{ predictionResult.riskScore.toFixed(2) }}</div>
              <div class="score-label">风险评分</div>
            </div>
            <div class="risk-level-badge">
              <span class="badge-text">{{ getRiskLevelText(predictionResult.riskLevel) }}</span>
            </div>
          </div>

          <div class="result-details">
            <div class="detail-item">
              <span class="detail-label">客户名称</span>
              <span class="detail-value">{{ predictionResult.customerName }}</span>
            </div>
            <div class="detail-item">
              <span class="detail-label">算法</span>
              <span class="detail-value">{{ getModelLabel(predictionResult.modelName) }}</span>
            </div>
            <div class="detail-item">
              <span class="detail-label">贷款金额</span>
              <span class="detail-value">¥{{ predictionResult.loanAmount.toLocaleString() }}</span>
            </div>
            <div class="detail-item">
              <span class="detail-label">债务收入比</span>
              <span class="detail-value">{{ (predictionResult.debtToIncomeRatio * 100).toFixed(1) }}%</span>
            </div>
          </div>

          <div class="factors-analysis">
            <h4>风险因素分析</h4>
            <div class="factors-list">
              <div
                v-for="(factor, index) in predictionResult.factors"
                :key="index"
                class="factor-item"
              >
                <div class="factor-header">
                  <span class="factor-name">{{ factor.name }}</span>
                  <span class="factor-weight">权重: {{ (factor.weight * 100).toFixed(0) }}%</span>
                </div>
                <div class="factor-bar">
                  <div
                    class="factor-fill"
                    :style="{ width: Math.min(factor.value * 1.2, 100) + '%' }"
                  ></div>
                </div>
                <div class="factor-value">{{ factor.value.toFixed(2) }}</div>
              </div>
            </div>
          </div>

          <!-- AI审批意见 -->
          <div class="approval-opinion-section">
            <h4>🤖 AI审批意见</h4>
            <div v-if="isGeneratingOpinion" class="opinion-loading">
              <div class="spinner"></div>
              <p>正在生成审批意见，请稍候...</p>
            </div>
            <div v-else-if="opinionError" class="opinion-error">
              <span class="error-icon">⚠️</span>
              <span>{{ opinionError }}</span>
            </div>
            <div v-else-if="approvalOpinion" class="opinion-content">
              <div class="opinion-text">{{ approvalOpinion }}</div>
              <button @click="copyOpinion" class="copy-btn" title="复制意见">
                📋 复制意见
              </button>
            </div>
            <div v-else class="opinion-empty">
              <p>等待生成审批意见...</p>
            </div>
          </div>

          <div class="action-buttons">
            <button @click="handleSavePrediction" class="save-btn">
              ✓ 保存预测
            </button>
            <button @click="resetForm" class="reset-btn">
              ↻ 重新预测
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { useCustomerStore } from '../stores/customerStore'
import { usePredictionStore, type Prediction } from '../stores/predictionStore'
import { useAuthStore } from '../stores/authStore'
import { useWorkflowStore } from '../stores/workflowStore'

const props = defineProps<{
  customerId?: string
}>()

const emit = defineEmits<{
  back: []
}>()

const customerStore = useCustomerStore()
const predictionStore = usePredictionStore()
const authStore = useAuthStore()
const workflowStore = useWorkflowStore()

const customers = computed(() => customerStore.customers)

const selectedCustomerId = ref('')
const selectedModel = ref<'rf' | 'xgb'>('rf')
const predictionResult = ref<Prediction | null>(null)
const approvalOpinion = ref<string>('')
const isGeneratingOpinion = ref(false)
const opinionError = ref<string>('')

const formData = ref({
  name: '',
  phone: '',
  email: '',
  loanAmount: 0,
  RevolvingUtilizationOfUnsecuredLines: 0.3,
  age: 30,
  NumberOfTime30_59DaysPastDueNotWorse: 0,
  DebtRatio: 0.3,
  MonthlyIncome: 8000,
  NumberOfOpenCreditLinesAndLoans: 6,
  NumberOfTimes90DaysLate: 0,
  NumberRealEstateLoansOrLines: 1,
  NumberOfTime60_89DaysPastDueNotWorse: 0,
  NumberOfDependents: 1
})

const currentCustomer = computed(() => {
  if (!selectedCustomerId.value) return null
  return customerStore.getCustomerById(selectedCustomerId.value) || null
})

watch(
  () => props.customerId,
  (customerId) => {
    if (customerId) {
      selectedCustomerId.value = customerId
      const customer = customerStore.getCustomerById(customerId)
      if (customer) {
        formData.value = {
          name: customer.name,
          phone: customer.phone,
          email: customer.email,
          loanAmount: customer.loanAmount,
          RevolvingUtilizationOfUnsecuredLines: 0.3,
          age: 30,
          NumberOfTime30_59DaysPastDueNotWorse: 0,
          DebtRatio: customer.monthlyIncome > 0 ? customer.existingDebts / customer.monthlyIncome : 0,
          MonthlyIncome: customer.monthlyIncome,
          NumberOfOpenCreditLinesAndLoans: Math.max(Math.round(customer.creditScore / 120), 1),
          NumberOfTimes90DaysLate: 0,
          NumberRealEstateLoansOrLines: Math.max(Math.round(customer.loanAmount / 1000000), 0),
          NumberOfTime60_89DaysPastDueNotWorse: 0,
          NumberOfDependents: 1
        }
      }
    }
  },
  { immediate: true }
)

watch(selectedCustomerId, (customerId) => {
  if (!customerId) return
  const customer = customerStore.getCustomerById(customerId)
  if (customer) {
    formData.value = {
      name: customer.name,
      phone: customer.phone,
      email: customer.email,
      loanAmount: customer.loanAmount,
      RevolvingUtilizationOfUnsecuredLines: 0.3,
      age: 30,
      NumberOfTime30_59DaysPastDueNotWorse: 0,
      DebtRatio: customer.monthlyIncome > 0 ? customer.existingDebts / customer.monthlyIncome : 0,
      MonthlyIncome: customer.monthlyIncome,
      NumberOfOpenCreditLinesAndLoans: Math.max(Math.round(customer.creditScore / 120), 1),
      NumberOfTimes90DaysLate: 0,
      NumberRealEstateLoansOrLines: Math.max(Math.round(customer.loanAmount / 1000000), 0),
      NumberOfTime60_89DaysPastDueNotWorse: 0,
      NumberOfDependents: 1
    }
  }
})

const isFormValid = computed(() => {
  return (
    formData.value.age >= 18 &&
    formData.value.loanAmount > 0 &&
    formData.value.MonthlyIncome > 0 &&
    formData.value.RevolvingUtilizationOfUnsecuredLines >= 0 &&
    formData.value.DebtRatio >= 0 &&
    formData.value.NumberOfOpenCreditLinesAndLoans >= 0 &&
    formData.value.NumberOfTimes90DaysLate >= 0 &&
    formData.value.NumberRealEstateLoansOrLines >= 0 &&
    formData.value.NumberOfTime30_59DaysPastDueNotWorse >= 0 &&
    formData.value.NumberOfTime60_89DaysPastDueNotWorse >= 0 &&
    formData.value.NumberOfDependents >= 0 &&
    (selectedCustomerId.value || (formData.value.name && formData.value.phone))
  )
})

function buildPredictionRecord(riskScore: number, riskLevel: 'low' | 'medium' | 'high'): Prediction {
  const debtToIncomeRatio = formData.value.DebtRatio
  const creditScoreNormalized = Math.max(0, Math.min(100, 100 - formData.value.RevolvingUtilizationOfUnsecuredLines * 100))
  const employmentStability = Math.max(0, Math.min(100, 100 - formData.value.NumberOfTimes90DaysLate * 10))

  const weights = {
    debtToIncome: 0.4,
    creditScore: 0.35,
    employment: 0.25
  }

  const factors = [
    { name: '债务收入比', value: debtToIncomeRatio, weight: weights.debtToIncome },
    { name: '信用评分', value: creditScoreNormalized, weight: weights.creditScore },
    { name: '就业稳定性', value: employmentStability, weight: weights.employment }
  ]

  return {
    id: `pred_${Date.now()}`,
    customerId: selectedCustomerId.value || '',
    customerName: formData.value.name || currentCustomer.value?.name || '未知客户',
    modelName: selectedModel.value,
    riskLevel,
    riskScore,
    loanAmount: formData.value.loanAmount,
    predictedAt: new Date(),
    debtToIncomeRatio,
    creditScoreNormalized,
    employmentStability,
    factors
  }
}

function handlePredict(): void {
  if (!isFormValid.value) return

  const features = {
    modelName: selectedModel.value,
    RevolvingUtilizationOfUnsecuredLines: formData.value.RevolvingUtilizationOfUnsecuredLines,
    age: formData.value.age,
    NumberOfTime30_59DaysPastDueNotWorse: formData.value.NumberOfTime30_59DaysPastDueNotWorse,
    DebtRatio: formData.value.DebtRatio,
    MonthlyIncome: formData.value.MonthlyIncome,
    NumberOfOpenCreditLinesAndLoans: formData.value.NumberOfOpenCreditLinesAndLoans,
    NumberOfTimes90DaysLate: formData.value.NumberOfTimes90DaysLate,
    NumberRealEstateLoansOrLines: formData.value.NumberRealEstateLoansOrLines,
    NumberOfTime60_89DaysPastDueNotWorse: formData.value.NumberOfTime60_89DaysPastDueNotWorse,
    NumberOfDependents: formData.value.NumberOfDependents
  }

  predictionStore.predictRemote(features).then((res: any) => {
    if (res && !res.error) {
      const scoreFromProb = Number((((res.riskProb ?? 0) as number) * 100).toFixed(2))
      predictionResult.value = buildPredictionRecord(
        scoreFromProb,
        (res.riskLevel || 'medium') as 'low' | 'medium' | 'high'
      )
      // 自动生成审批意见
      if (predictionResult.value) {
        generateApprovalOpinion(predictionResult.value)
      }
    } else {
      // 后端不可用，回退到本地计算
      let customerId = selectedCustomerId.value
      let customerName = formData.value.name

      if (selectedCustomerId.value) {
        const customer = customerStore.getCustomerById(selectedCustomerId.value)
        if (customer) {
          customerId = customer.id
          customerName = customer.name
          formData.value.loanAmount = customer.loanAmount
          formData.value.MonthlyIncome = customer.monthlyIncome
          formData.value.DebtRatio = customer.monthlyIncome > 0 ? customer.existingDebts / customer.monthlyIncome : 0
        }
      }

      const localScore = Math.max(
        0,
        Math.min(
          100,
          formData.value.RevolvingUtilizationOfUnsecuredLines * 25 +
            formData.value.DebtRatio * 25 +
            formData.value.NumberOfTimes90DaysLate * 12 +
            formData.value.NumberOfTime30_59DaysPastDueNotWorse * 8 +
            formData.value.NumberOfTime60_89DaysPastDueNotWorse * 10 +
            formData.value.NumberOfDependents * 2
        )
      )
      const localLevel: 'low' | 'medium' | 'high' = localScore <= 35 ? 'low' : localScore <= 70 ? 'medium' : 'high'
      predictionResult.value = {
        ...buildPredictionRecord(Number(localScore.toFixed(2)), localLevel),
        customerId,
        customerName
      }
      // 自动生成审批意见
      if (predictionResult.value) {
        generateApprovalOpinion(predictionResult.value)
      }
    }
  }).catch(() => {
    // 出错时回退到本地计算
    let customerId = selectedCustomerId.value
    let customerName = formData.value.name

    if (selectedCustomerId.value) {
      const customer = customerStore.getCustomerById(selectedCustomerId.value)
      if (customer) {
        customerId = customer.id
        customerName = customer.name
        formData.value.loanAmount = customer.loanAmount
        formData.value.MonthlyIncome = customer.monthlyIncome
        formData.value.DebtRatio = customer.monthlyIncome > 0 ? customer.existingDebts / customer.monthlyIncome : 0
      }
    }

    const localScore = Math.max(
      0,
      Math.min(
        100,
        formData.value.RevolvingUtilizationOfUnsecuredLines * 25 +
          formData.value.DebtRatio * 25 +
          formData.value.NumberOfTimes90DaysLate * 12 +
          formData.value.NumberOfTime30_59DaysPastDueNotWorse * 8 +
          formData.value.NumberOfTime60_89DaysPastDueNotWorse * 10 +
          formData.value.NumberOfDependents * 2
      )
    )
    const localLevel: 'low' | 'medium' | 'high' = localScore <= 35 ? 'low' : localScore <= 70 ? 'medium' : 'high'
    predictionResult.value = {
      ...buildPredictionRecord(Number(localScore.toFixed(2)), localLevel),
      customerId,
      customerName
    }
    // 自动生成审批意见
    if (predictionResult.value) {
      generateApprovalOpinion(predictionResult.value)
    }
  })
}

async function generateApprovalOpinion(prediction: Prediction): Promise<void> {
  if (!prediction) return

  isGeneratingOpinion.value = true
  opinionError.value = ''
  approvalOpinion.value = ''

  try {
    // 构建客户画像信息
    const customerProfile = {
      age: formData.value.age,
      debt_ratio: formData.value.DebtRatio,
      monthly_income: formData.value.MonthlyIncome,
      revolving_utilization: formData.value.RevolvingUtilizationOfUnsecuredLines,
      open_credit_lines: formData.value.NumberOfOpenCreditLinesAndLoans,
      late_30_59_days: formData.value.NumberOfTime30_59DaysPastDueNotWorse,
      late_60_89_days: formData.value.NumberOfTime60_89DaysPastDueNotWorse,
      late_90_days: formData.value.NumberOfTimes90DaysLate,
      real_estate_loans: formData.value.NumberRealEstateLoansOrLines,
      dependents: formData.value.NumberOfDependents
    }

    const response = await fetch('http://localhost:8000/workflow/generate-approval-opinion-sync', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        customerId: prediction.customerId || `CUST_${Date.now()}`,
        customerName: prediction.customerName,
        loanAmount: Number(prediction.loanAmount),
        riskScore: Math.round(prediction.riskScore),
        riskLevel: String(prediction.riskLevel || 'medium'),
        customerProfile: customerProfile,
        riskControlStrategy: getRiskControlStrategy(prediction.riskLevel),
        model: 'deepseek-r1-0528'
      })
    })

    console.log('API Request Data:', {
      customerId: prediction.customerId || `CUST_${Date.now()}`,
      customerName: prediction.customerName,
      loanAmount: Number(prediction.loanAmount),
      riskScore: Math.round(prediction.riskScore),
      riskLevel: String(prediction.riskLevel || 'medium'),
      customerProfile: customerProfile,
      riskControlStrategy: getRiskControlStrategy(prediction.riskLevel),
      model: 'deepseek-r1-0528'
    })

    if (!response.ok) {
      const errorData = await response.json()
      console.error('API Error Response:', errorData)
      throw new Error(`API request failed: ${response.statusText}. Details: ${JSON.stringify(errorData)}`)
    }

    const data = await response.json()

    if (data.error) {
      opinionError.value = data.error
    } else {
      approvalOpinion.value = data.opinion || ''
    }
  } catch (error) {
    opinionError.value = `生成审批意见失败: ${error instanceof Error ? error.message : String(error)}`
    console.error('Error generating approval opinion:', error)
  } finally {
    isGeneratingOpinion.value = false
  }
}

function getRiskControlStrategy(riskLevel: string): string {
  const strategies: Record<string, string> = {
    low: '低风险客户可快速审批',
    medium: '中等风险客户可申请有条件批准，如提高首付比例或提供担保',
    high: '高风险客户需提供担保或提高利率，必要时需人工复审'
  }
  return strategies[riskLevel] || '根据风险等级确定审批策略'
}

async function handleSavePrediction(): Promise<void> {
  if (!selectedCustomerId.value && predictionResult.value) {
    customerStore.addCustomer(
      formData.value.name,
      formData.value.phone,
      formData.value.email || `${formData.value.name}@example.com`,
      formData.value.loanAmount,
      formData.value.MonthlyIncome,
      Math.max(300, Math.min(850, Math.round((1 - Math.min(formData.value.RevolvingUtilizationOfUnsecuredLines, 1)) * 800))),
      0,
      formData.value.DebtRatio * formData.value.MonthlyIncome
    )
  }

  if (predictionResult.value) {
    predictionStore.savePredictionRecord(predictionResult.value)
    try {
      await workflowStore.createApprovalFromPrediction(
        predictionResult.value,
        authStore.currentUser?.username || 'system'
      )
      await workflowStore.logAction(
        authStore.currentUser?.username || 'system',
        'prediction',
        'SAVE_PREDICTION',
        `保存客户 ${predictionResult.value.customerName} 的预测并生成审批单`
      )
    } catch (error) {
      console.error('Failed to create workflow record', error)
    }
  }
  resetForm()
}

function resetForm(): void {
  selectedCustomerId.value = ''
  selectedModel.value = 'rf'
  predictionResult.value = null
  approvalOpinion.value = ''
  opinionError.value = ''
  isGeneratingOpinion.value = false
  formData.value = {
    name: '',
    phone: '',
    email: '',
    loanAmount: 0,
    RevolvingUtilizationOfUnsecuredLines: 0.3,
    age: 30,
    NumberOfTime30_59DaysPastDueNotWorse: 0,
    DebtRatio: 0.3,
    MonthlyIncome: 8000,
    NumberOfOpenCreditLinesAndLoans: 6,
    NumberOfTimes90DaysLate: 0,
    NumberRealEstateLoansOrLines: 1,
    NumberOfTime60_89DaysPastDueNotWorse: 0,
    NumberOfDependents: 1
  }
}

function getRiskLevelText(level: string): string {
  const map: Record<string, string> = {
    low: '低风险',
    medium: '中风险',
    high: '高风险'
  }
  return map[level] || '未知'
}

function getModelLabel(modelName?: string): string {
  return modelName === 'xgb' ? 'XGBoost' : '随机森林'
}

function copyOpinion(): void {
  if (approvalOpinion.value) {
    navigator.clipboard.writeText(approvalOpinion.value).then(() => {
      alert('审批意见已复制到剪贴板')
    }).catch(() => {
      alert('复制失败，请重试')
    })
  }
}
</script>

<style scoped>
.predict-content {
  padding: 30px;
  animation: fadeIn 0.3s ease-out;
}

.predict-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.predict-header h2 {
  margin: 0;
  font-size: 28px;
  color: #333;
}

.back-btn {
  padding: 10px 20px;
  background: #f0f0f0;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
}

.back-btn:hover {
  background: #e0e0e0;
}

.predict-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 30px;
}

.form-section,
.result-section {
  background: white;
  padding: 30px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.form-section h3,
.result-section h3 {
  margin: 0 0 20px 0;
  font-size: 20px;
  color: #333;
}

.predict-form {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.form-group {
  display: flex;
  flex-direction: column;
}

.form-group label {
  font-size: 14px;
  font-weight: 600;
  color: #333;
  margin-bottom: 8px;
}

.form-input {
  padding: 12px;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  font-size: 14px;
  transition: all 0.3s;
}

.form-input:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 15px;
}

.form-row .form-group.full-width {
  grid-column: 1 / -1;
}

.score-hint {
  font-size: 12px;
  color: #667eea;
  margin-top: 4px;
}

.submit-btn {
  padding: 14px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  transition: all 0.3s;
  margin-top: 10px;
}

.submit-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
}

.submit-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.result-card {
  border-left: 5px solid;
  animation: slideInRight 0.3s ease-out;
}

@keyframes slideInRight {
  from {
    opacity: 0;
    transform: translateX(20px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

.result-card.risk-low {
  border-left-color: #4caf50;
}

.result-card.risk-medium {
  border-left-color: #ff9800;
}

.result-card.risk-high {
  border-left-color: #f44336;
}

.result-risk-score {
  display: flex;
  align-items: center;
  gap: 30px;
  margin-bottom: 25px;
  padding: 20px;
  background: #f5f5f5;
  border-radius: 8px;
}

.score-display {
  text-align: center;
}

.score-number {
  font-size: 48px;
  font-weight: 700;
  color: #333;
}

.score-label {
  font-size: 12px;
  color: #999;
  margin-top: 5px;
}

.risk-level-badge {
  flex: 1;
}

.badge-text {
  display: inline-block;
  padding: 8px 16px;
  border-radius: 20px;
  color: white;
  font-weight: 600;
  font-size: 14px;
}

.result-card.risk-low .badge-text {
  background: #4caf50;
}

.result-card.risk-medium .badge-text {
  background: #ff9800;
}

.result-card.risk-high .badge-text {
  background: #f44336;
}

.result-details {
  margin-bottom: 25px;
  padding: 15px;
  background: #f9f9f9;
  border-radius: 8px;
}

.detail-item {
  display: flex;
  justify-content: space-between;
  padding: 8px 0;
  border-bottom: 1px solid #e0e0e0;
}

.detail-item:last-child {
  border-bottom: none;
}

.detail-label {
  color: #999;
  font-size: 13px;
}

.detail-value {
  color: #333;
  font-weight: 600;
}

.factors-analysis {
  margin-bottom: 25px;
}

.factors-analysis h4 {
  margin: 0 0 15px 0;
  font-size: 14px;
  color: #333;
}

.factors-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.factor-item {
  padding: 12px;
  background: #f9f9f9;
  border-radius: 8px;
}

.factor-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  font-size: 13px;
}

.factor-name {
  font-weight: 600;
  color: #333;
}

.factor-weight {
  color: #999;
}

.factor-bar {
  width: 100%;
  height: 6px;
  background: #e0e0e0;
  border-radius: 3px;
  overflow: hidden;
  margin-bottom: 4px;
}

.factor-fill {
  height: 100%;
  background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
}

.factor-value {
  font-size: 12px;
  color: #667eea;
  font-weight: 600;
  text-align: right;
}

.approval-opinion-section {
  margin-bottom: 25px;
  padding: 15px;
  background: #f0f7ff;
  border: 1px solid #b3d9ff;
  border-radius: 8px;
}

.approval-opinion-section h4 {
  margin: 0 0 15px 0;
  font-size: 15px;
  color: #0066cc;
  font-weight: 600;
}

.opinion-loading {
  text-align: center;
  padding: 20px;
}

.spinner {
  border: 3px solid #f3f3f3;
  border-top: 3px solid #667eea;
  border-radius: 50%;
  width: 30px;
  height: 30px;
  animation: spin 1s linear infinite;
  margin: 0 auto 10px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.opinion-loading p {
  margin: 0;
  color: #667eea;
  font-size: 13px;
}

.opinion-error {
  padding: 12px;
  background: #ffebee;
  border: 1px solid #ef5350;
  border-radius: 6px;
  color: #c62828;
  font-size: 13px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.error-icon {
  font-size: 16px;
}

.opinion-content {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.opinion-text {
  padding: 12px;
  background: white;
  border: 1px solid #b3d9ff;
  border-radius: 6px;
  color: #333;
  font-size: 13px;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
}

.copy-btn {
  padding: 8px 12px;
  background: #667eea;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  align-self: flex-start;
}

.copy-btn:hover {
  background: #5568d3;
  transform: translateY(-1px);
}

.opinion-empty {
  padding: 15px;
  text-align: center;
  color: #999;
  font-size: 13px;
  font-style: italic;
}

.approval-opinion-section {
  margin-bottom: 25px;
  padding: 15px;
  background: #f0f7ff;
  border: 1px solid #b3d9ff;
  border-radius: 8px;
}

.approval-opinion-section h4 {
  margin: 0 0 15px 0;
  font-size: 15px;
  color: #0066cc;
  font-weight: 600;
}

.opinion-loading {
  text-align: center;
  padding: 20px;
}

.spinner {
  border: 3px solid #f3f3f3;
  border-top: 3px solid #667eea;
  border-radius: 50%;
  width: 30px;
  height: 30px;
  animation: spin 1s linear infinite;
  margin: 0 auto 10px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.opinion-loading p {
  margin: 0;
  color: #667eea;
  font-size: 13px;
}

.opinion-error {
  padding: 12px;
  background: #ffebee;
  border: 1px solid #ef5350;
  border-radius: 6px;
  color: #c62828;
  font-size: 13px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.error-icon {
  font-size: 16px;
}

.opinion-content {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.opinion-text {
  padding: 12px;
  background: white;
  border: 1px solid #b3d9ff;
  border-radius: 6px;
  color: #333;
  font-size: 13px;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
}

.copy-btn {
  padding: 8px 12px;
  background: #667eea;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  align-self: flex-start;
}

.copy-btn:hover {
  background: #5568d3;
  transform: translateY(-1px);
}

.opinion-empty {
  padding: 15px;
  text-align: center;
  color: #999;
  font-size: 13px;
  font-style: italic;
}

.action-buttons {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.save-btn,
.reset-btn {
  padding: 12px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s;
}

.save-btn {
  background: #4caf50;
  color: white;
}

.save-btn:hover {
  background: #45a049;
}

.reset-btn {
  background: #f0f0f0;
  color: #333;
}

.reset-btn:hover {
  background: #e0e0e0;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

@media (max-width: 1024px) {
  .predict-container {
    grid-template-columns: 1fr;
  }
}
</style>
