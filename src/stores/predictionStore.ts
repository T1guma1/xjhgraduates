import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export type RiskLevel = 'low' | 'medium' | 'high'

export interface Prediction {
  id: string
  customerId: string
  customerName: string
  modelName?: 'rf' | 'xgb'
  riskLevel: RiskLevel
  riskScore: number // 0-100
  loanAmount: number
  predictedAt: Date
  debtToIncomeRatio: number
  creditScoreNormalized: number
  employmentStability: number
  factors: {
    name: string
    value: number
    weight: number
  }[]
}

export const usePredictionStore = defineStore('prediction', () => {
  const predictions = ref<Prediction[]>(loadPredictionsFromStorage())

  // 调用远端预测 API（FastAPI）并返回结果 JSON
  async function predictRemote(features: {
    modelName?: 'rf' | 'xgb'
    RevolvingUtilizationOfUnsecuredLines: number
    age: number
    NumberOfTime30_59DaysPastDueNotWorse: number
    DebtRatio: number
    MonthlyIncome: number
    NumberOfOpenCreditLinesAndLoans: number
    NumberOfTimes90DaysLate: number
    NumberRealEstateLoansOrLines: number
    NumberOfTime60_89DaysPastDueNotWorse: number
    NumberOfDependents: number
  }): Promise<any> {
    try {
      const res = await fetch('http://localhost:8000/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(features)
      })
      return await res.json()
    } catch (error) {
      console.error('predictRemote error', error)
      throw error
    }
  }

  function addPrediction(
    customerId: string,
    customerName: string,
    modelName: 'rf' | 'xgb',
    loanAmount: number,
    monthlyIncome: number,
    creditScore: number,
    employmentYears: number,
    existingDebts: number
  ): Prediction {
    // 计算风险评分
    const debtToIncomeRatio = (existingDebts + loanAmount / 360) / monthlyIncome
    const creditScoreNormalized = (creditScore / 800) * 100
    const employmentStability = Math.min((employmentYears / 10) * 100, 100)

    // 加权计算
    const weights = {
      debtToIncome: 0.4,
      creditScore: 0.35,
      employment: 0.25
    }

    const debtScore = Math.min(debtToIncomeRatio * 100, 100)
    const riskScore = Math.round(
      debtScore * weights.debtToIncome +
      (100 - creditScoreNormalized) * weights.creditScore +
      (100 - employmentStability) * weights.employment
    )

    let riskLevel: RiskLevel
    if (riskScore <= 35) {
      riskLevel = 'low'
    } else if (riskScore <= 70) {
      riskLevel = 'medium'
    } else {
      riskLevel = 'high'
    }

    const factors = [
      { name: '债务收入比', value: debtToIncomeRatio, weight: weights.debtToIncome },
      { name: '信用评分', value: creditScoreNormalized, weight: weights.creditScore },
      { name: '就业稳定性', value: employmentStability, weight: weights.employment }
    ]

    const prediction: Prediction = {
      id: `pred_${Date.now()}`,
      customerId,
      customerName,
      modelName,
      riskLevel,
      riskScore,
      loanAmount,
      predictedAt: new Date(),
      debtToIncomeRatio,
      creditScoreNormalized,
      employmentStability,
      factors
    }

    predictions.value.unshift(prediction)
    persistPredictions()
    return prediction
  }

  function savePredictionRecord(prediction: Prediction): Prediction {
    const index = predictions.value.findIndex(item => item.id === prediction.id)
    if (index >= 0) {
      predictions.value.splice(index, 1, prediction)
    } else {
      predictions.value.unshift(prediction)
    }
    persistPredictions()
    return prediction
  }

  function deletePrediction(id: string): void {
    predictions.value = predictions.value.filter(p => p.id !== id)
    persistPredictions()
  }

  const riskDistribution = computed(() => {
    const low = predictions.value.filter(p => p.riskLevel === 'low').length
    const medium = predictions.value.filter(p => p.riskLevel === 'medium').length
    const high = predictions.value.filter(p => p.riskLevel === 'high').length
    return { low, medium, high }
  })

  const averageRiskScore = computed(() => {
    if (predictions.value.length === 0) return 0
    return Math.round(
      predictions.value.reduce((sum, p) => sum + p.riskScore, 0) /
      predictions.value.length
    )
  })

  const predictedLoanAmount = computed(() => {
    return predictions.value.reduce((sum, p) => sum + p.loanAmount, 0)
  })

  function persistPredictions(): void {
    const serialized = JSON.stringify(predictions.value.map(p => ({
      ...p,
      predictedAt: p.predictedAt.toISOString()
    })))
    localStorage.setItem('predictions', serialized)
  }

  function loadPredictionsFromStorage(): Prediction[] {
    try {
      const stored = localStorage.getItem('predictions')
      if (!stored) return []
      const parsed = JSON.parse(stored)
      return parsed.map((p: any) => ({
        ...p,
        modelName: p.modelName || 'rf',
        predictedAt: new Date(p.predictedAt)
      }))
    } catch (error) {
      console.error('Failed to load predictions from storage:', error)
      return []
    }
  }

  return {
    predictions,
    addPrediction,
    savePredictionRecord,
    predictRemote,
    deletePrediction,
    riskDistribution,
    averageRiskScore,
    predictedLoanAmount
  }
})
