<template>
  <div class="analytics-content">
    <div class="analytics-header">
      <h2>数据分析</h2>
      <button @click="emit('back')" class="back-btn">← 返回</button>
    </div>

    <div class="analytics-container">
      <!-- 风险分布饼图 -->
      <div class="chart-item">
        <h3>风险等级分布</h3>
        <div ref="riskDistributionChart" class="chart"></div>
      </div>

      <!-- 风险评分趋势 -->
      <div class="chart-item">
        <h3>风险评分趋势</h3>
        <div ref="riskTrendChart" class="chart"></div>
      </div>

      <!-- 贷款金额分布 -->
      <div class="chart-item">
        <h3>贷款金额分布</h3>
        <div ref="loanDistributionChart" class="chart"></div>
      </div>

      <!-- 信用评分分布 -->
      <div class="chart-item">
        <h3>信用评分分布</h3>
        <div ref="creditScoreChart" class="chart"></div>
      </div>

      <!-- 债务收入比分析 -->
      <div class="chart-item full-width">
        <h3>债务收入比分析</h3>
        <div ref="debtRatioChart" class="chart"></div>
      </div>

      <!-- 风险因素影响 -->
      <div class="chart-item full-width">
        <h3>平均风险因素权重</h3>
        <div ref="factorsChart" class="chart"></div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import * as echarts from 'echarts'
import { usePredictionStore } from '../stores/predictionStore'

const emit = defineEmits<{
  back: []
}>()

const predictionStore = usePredictionStore()

const predictions = computed(() => predictionStore.predictions)
const riskDistribution = computed(() => predictionStore.riskDistribution)

// 图表 refs
const riskDistributionChart = ref<HTMLElement>()
const riskTrendChart = ref<HTMLElement>()
const loanDistributionChart = ref<HTMLElement>()
const creditScoreChart = ref<HTMLElement>()
const debtRatioChart = ref<HTMLElement>()
const factorsChart = ref<HTMLElement>()

onMounted(() => {
  // 等待 DOM 渲染完成
  setTimeout(() => {
    initCharts()
  }, 100)
})

function initCharts(): void {
  initRiskDistributionChart()
  initRiskTrendChart()
  initLoanDistributionChart()
  initCreditScoreChart()
  initDebtRatioChart()
  initFactorsChart()
}

function initRiskDistributionChart(): void {
  if (!riskDistributionChart.value) return

  const chart = echarts.init(riskDistributionChart.value)
  const option = {
    tooltip: { trigger: 'item' },
    color: ['#4caf50', '#ff9800', '#f44336'],
    series: [
      {
        name: '预测数',
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: false,
          position: 'center'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 20,
            fontWeight: 'bold'
          }
        },
        labelLine: { show: false },
        data: [
          { value: riskDistribution.value.low, name: '低风险' },
          { value: riskDistribution.value.medium, name: '中风险' },
          { value: riskDistribution.value.high, name: '高风险' }
        ]
      }
    ]
  }
  chart.setOption(option)
  window.addEventListener('resize', () => chart.resize())
}

function initRiskTrendChart(): void {
  if (!riskTrendChart.value) return

  const chart = echarts.init(riskTrendChart.value)
  const sortedPredictions = [...predictions.value]
    .sort((a, b) => a.predictedAt.getTime() - b.predictedAt.getTime())
    .slice(-10)

  const dates = sortedPredictions.map(p =>
    new Date(p.predictedAt).toLocaleDateString('zh-CN', {
      month: '2-digit',
      day: '2-digit'
    })
  )
  const scores = sortedPredictions.map(p => p.riskScore)

  const option = {
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(0,0,0,0.7)',
      borderColor: '#777',
      borderWidth: 1,
      textStyle: { color: '#fff' }
    },
    xAxis: {
      type: 'category',
      data: dates,
      boundaryGap: false,
      axisLine: { lineStyle: { color: '#ddd' } }
    },
    yAxis: {
      type: 'value',
      min: 0,
      max: 100,
      axisLine: { lineStyle: { color: '#ddd' } },
      splitLine: { lineStyle: { color: '#eee' } }
    },
    series: [
      {
        name: '风险评分',
        type: 'line',
        data: scores,
        smooth: true,
        itemStyle: { color: '#667eea' },
        areaStyle: { color: 'rgba(102,126,234,0.2)' },
        lineStyle: { width: 3 }
      }
    ],
    grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true }
  }
  chart.setOption(option)
  window.addEventListener('resize', () => chart.resize())
}

function initLoanDistributionChart(): void {
  if (!loanDistributionChart.value) return

  const chart = echarts.init(loanDistributionChart.value)

  // 分组统计
  const groups: Record<string, number> = {
    '10-50万': 0,
    '50-100万': 0,
    '100-200万': 0,
    '200-300万': 0,
    '300万+': 0
  }

  predictions.value.forEach(p => {
    const amount = p.loanAmount
    if (amount < 500000) groups['10-50万']++
    else if (amount < 1000000) groups['50-100万']++
    else if (amount < 2000000) groups['100-200万']++
    else if (amount < 3000000) groups['200-300万']++
    else groups['300万+']++
  })

  const option = {
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    xAxis: {
      type: 'category',
      data: Object.keys(groups),
      axisLine: { lineStyle: { color: '#ddd' } }
    },
    yAxis: {
      type: 'value',
      axisLine: { lineStyle: { color: '#ddd' } },
      splitLine: { lineStyle: { color: '#eee' } }
    },
    series: [
      {
        name: '数量',
        type: 'bar',
        data: Object.values(groups),
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#667eea' },
            { offset: 1, color: '#764ba2' }
          ])
        }
      }
    ],
    grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true }
  }
  chart.setOption(option)
  window.addEventListener('resize', () => chart.resize())
}

function initCreditScoreChart(): void {
  if (!creditScoreChart.value) return

  const chart = echarts.init(creditScoreChart.value)

  // 分组统计信用评分
  const groups: Record<string, number> = {
    '300-400': 0,
    '400-500': 0,
    '500-600': 0,
    '600-700': 0,
    '700-800': 0
  }

  predictions.value.forEach(p => {
    const score = p.creditScoreNormalized
    if (score < 400) groups['300-400']++
    else if (score < 500) groups['400-500']++
    else if (score < 600) groups['500-600']++
    else if (score < 700) groups['600-700']++
    else groups['700-800']++
  })

  const option = {
    tooltip: { trigger: 'item' },
    color: ['#ff9800', '#ff7043', '#f4511e', '#e64a19', '#d84315'],
    series: [
      {
        name: '数量',
        type: 'pie',
        radius: '50%',
        label: { formatter: '{b}: {c}' },
        emphasis: {
          itemStyle: { shadowBlur: 10, shadowOffsetX: 0, shadowColor: 'rgba(0, 0, 0, 0.5)' }
        },
        data: Object.entries(groups).map(([name, value]) => ({ name, value }))
      }
    ]
  }
  chart.setOption(option)
  window.addEventListener('resize', () => chart.resize())
}

function initDebtRatioChart(): void {
  if (!debtRatioChart.value) return

  const chart = echarts.init(debtRatioChart.value)

  const sortedPredictions = [...predictions.value]
    .sort((a, b) => a.predictedAt.getTime() - b.predictedAt.getTime())
    .slice(-15)

  const dates = sortedPredictions.map(p =>
    new Date(p.predictedAt).toLocaleDateString('zh-CN', { month: '2-digit', day: '2-digit' })
  )
  const ratios = sortedPredictions.map(p => +(p.debtToIncomeRatio * 100).toFixed(1))

  const option = {
    tooltip: {
      trigger: 'axis',
      formatter: '{b}: {c}%'
    },
    xAxis: {
      type: 'category',
      data: dates,
      axisLine: { lineStyle: { color: '#ddd' } }
    },
    yAxis: {
      type: 'value',
      name: '(%)',
      axisLine: { lineStyle: { color: '#ddd' } },
      splitLine: { lineStyle: { color: '#eee' } }
    },
    series: [
      {
        name: '债务收入比',
        type: 'scatter',
        data: ratios.map((v, i) => [i, v]),
        symbolSize: 8,
        itemStyle: { color: '#f44336' },
        smooth: false
      },
      {
        name: '趋势',
        type: 'line',
        data: ratios,
        smooth: true,
        lineStyle: { color: '#f44336', width: 2, type: 'dashed' },
        areaStyle: { color: 'rgba(244,67,54,0.1)' }
      }
    ],
    grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true }
  }
  chart.setOption(option)
  window.addEventListener('resize', () => chart.resize())
}

function initFactorsChart(): void {
  if (!factorsChart.value) return

  const chart = echarts.init(factorsChart.value)

  // 计算平均因素值
  const factorTotals: Record<string, { sum: number; count: number }> = {
    '债务收入比': { sum: 0, count: 0 },
    '信用评分': { sum: 0, count: 0 },
    '就业稳定性': { sum: 0, count: 0 }
  }

  predictions.value.forEach(p => {
    if (factorTotals['债务收入比']) {
      factorTotals['债务收入比'].sum += p.debtToIncomeRatio * 100
      factorTotals['债务收入比'].count++
    }
    if (factorTotals['信用评分']) {
      factorTotals['信用评分'].sum += p.creditScoreNormalized
      factorTotals['信用评分'].count++
    }
    if (factorTotals['就业稳定性']) {
      factorTotals['就业稳定性'].sum += p.employmentStability
      factorTotals['就业稳定性'].count++
    }
  })

  const factors = Object.entries(factorTotals).map(([name, { sum, count }]) => ({
    name,
    value: count > 0 ? Math.round(sum / count) : 0
  }))

  const option = {
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    radar: {
      indicator: factors.map(f => ({ name: f.name, max: 100 })),
      shape: 'polygon',
      splitNumber: 4,
      axisLine: { lineStyle: { color: ['#ddd', '#eee', '#f5f5f5', '#fff'] } },
      splitLine: { lineStyle: { color: '#eee' } },
      splitArea: { areaStyle: { color: ['rgba(102,126,234,0.1)', 'rgba(102,126,234,0.2)'] } }
    },
    series: [
      {
        name: '平均值',
        type: 'radar',
        data: [
          {
            value: factors.map(f => f.value),
            name: '平均值',
            areaStyle: { color: 'rgba(102,126,234,0.3)' },
            lineStyle: { color: '#667eea' },
            itemStyle: { color: '#667eea' }
          }
        ]
      }
    ]
  }
  chart.setOption(option)
  window.addEventListener('resize', () => chart.resize())
}
</script>

<style scoped>
.analytics-content {
  padding: 30px;
  animation: fadeIn 0.3s ease-out;
}

.analytics-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.analytics-header h2 {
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

.analytics-container {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
  gap: 30px;
}

.chart-item {
  background: white;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  animation: slideIn 0.3s ease-out;
}

.chart-item.full-width {
  grid-column: 1 / -1;
}

.chart-item h3 {
  margin: 0 0 20px 0;
  font-size: 18px;
  color: #333;
  font-weight: 600;
}

.chart {
  width: 100%;
  height: 300px;
}

.chart-item.full-width .chart {
  height: 400px;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

@media (max-width: 768px) {
  .analytics-container {
    grid-template-columns: 1fr;
  }

  .chart-item.full-width {
    grid-column: 1;
  }

  .analytics-content {
    padding: 15px;
  }
}
</style>
