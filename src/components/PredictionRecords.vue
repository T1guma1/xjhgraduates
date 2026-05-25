<template>
  <div class="records-content">
    <div class="records-header">
      <h2>预测记录</h2>
      <div class="header-actions">
        <input
          v-model="searchQuery"
          type="text"
          placeholder="搜索客户名称..."
          class="search-input"
        />
        <button @click="emit('back')" class="back-btn">← 返回</button>
      </div>
    </div>

    <!-- 过滤器 -->
    <div class="filter-section">
      <div class="filter-group">
        <label>风险等级</label>
        <select v-model="filterRiskLevel" class="filter-select">
          <option value="">全部</option>
          <option value="low">低风险</option>
          <option value="medium">中风险</option>
          <option value="high">高风险</option>
        </select>
      </div>
      <div class="filter-group">
        <label>排序方式</label>
        <select v-model="sortBy" class="filter-select">
          <option value="latest">最新在前</option>
          <option value="oldest">最旧在前</option>
          <option value="riskHigh">风险最高</option>
          <option value="riskLow">风险最低</option>
        </select>
      </div>
    </div>

    <!-- 预测记录表格 -->
    <div class="records-container">
      <div v-if="filteredPredictions.length === 0" class="empty-state">
        <p>暂无预测记录</p>
      </div>
      <div v-else class="records-table">
        <div class="table-header">
          <div class="col col-name">客户名称</div>
          <div class="col col-model">算法</div>
          <div class="col col-amount">贷款金额</div>
          <div class="col col-score">风险评分</div>
          <div class="col col-level">风险等级</div>
          <div class="col col-debtRatio">债务收入比</div>
          <div class="col col-date">预测时间</div>
          <div class="col col-actions">操作</div>
        </div>
        <div
          v-for="record in filteredPredictions"
          :key="record.id"
          class="table-row"
          :class="{ 'expand': expandedId === record.id }"
        >
          <div class="col col-name">
            <span class="name-text">{{ record.customerName }}</span>
          </div>
          <div class="col col-model">
            <span class="model-badge">{{ getModelLabel(record.modelName) }}</span>
          </div>
          <div class="col col-amount">
            ¥{{ record.loanAmount.toLocaleString() }}
          </div>
          <div class="col col-score">
            <div class="score-badge">{{ record.riskScore }}</div>
          </div>
          <div class="col col-level">
            <span class="risk-badge" :class="`risk-${record.riskLevel}`">
              {{ getRiskLevelText(record.riskLevel) }}
            </span>
          </div>
          <div class="col col-debtRatio">
            {{ (record.debtToIncomeRatio * 100).toFixed(1) }}%
          </div>
          <div class="col col-date">
            {{ formatDate(record.predictedAt) }}
          </div>
          <div class="col col-actions">
            <button
              @click="toggleExpand(record.id)"
              class="action-btn detail-btn"
              title="查看详情"
            >
              📋
            </button>
            <button
              @click="exportRecord(record)"
              class="action-btn export-btn"
              title="导出"
            >
              💾
            </button>
            <button
              @click="deleteRecord(record.id)"
              class="action-btn delete-btn"
              title="删除"
            >
              🗑️
            </button>
          </div>

          <!-- 展开的详情 -->
          <div v-if="expandedId === record.id" class="detail-expand">
            <div class="detail-content">
              <div class="detail-section">
                <h4>基础信息</h4>
                <div class="detail-items">
                  <div class="detail-item">
                    <span class="label">贷款金额</span>
                    <span class="value">¥{{ record.loanAmount.toLocaleString() }}</span>
                  </div>
                  <div class="detail-item">
                    <span class="label">预测ID</span>
                    <span class="value code">{{ record.id }}</span>
                  </div>
                </div>
              </div>

              <div class="detail-section">
                <h4>风险分析</h4>
                <div class="factors-display">
                  <div
                    v-for="(factor, idx) in record.factors"
                    :key="idx"
                    class="factor-bar"
                  >
                    <div class="factor-info">
                      <span class="factor-name">{{ factor.name }}</span>
                      <span class="factor-value">{{ factor.value.toFixed(2) }}</span>
                    </div>
                    <div class="progress-bar">
                      <div
                        class="progress-fill"
                        :style="{ width: Math.min(factor.value * 1.2, 100) + '%' }"
                      ></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 批量操作 -->
    <div v-if="predictions.length > 0" class="batch-actions">
      <button @click="exportAll" class="batch-btn export-all-btn">
        📊 导出所有数据
      </button>
      <button
        @click="clearAllRecords"
        class="batch-btn clear-all-btn"
        v-if="predictions.length > 0"
      >
        🗑️ 清空所有记录
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { usePredictionStore, type Prediction } from '../stores/predictionStore'
import * as XLSX from 'xlsx'

const emit = defineEmits<{
  back: []
}>()

const predictionStore = usePredictionStore()
const predictions = computed(() => predictionStore.predictions)

const searchQuery = ref('')
const filterRiskLevel = ref('')
const sortBy = ref('latest')
const expandedId = ref<string | null>(null)

const filteredPredictions = computed(() => {
  let result = predictions.value.filter(p => {
    const matchesSearch = p.customerName
      .toLowerCase()
      .includes(searchQuery.value.toLowerCase())
    const matchesRisk = !filterRiskLevel.value || p.riskLevel === filterRiskLevel.value
    return matchesSearch && matchesRisk
  })

  // 排序
  result.sort((a, b) => {
    switch (sortBy.value) {
      case 'oldest':
        return a.predictedAt.getTime() - b.predictedAt.getTime()
      case 'riskHigh':
        return b.riskScore - a.riskScore
      case 'riskLow':
        return a.riskScore - b.riskScore
      case 'latest':
      default:
        return b.predictedAt.getTime() - a.predictedAt.getTime()
    }
  })

  return result
})

function formatDate(date: Date): string {
  return new Date(date).toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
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

function toggleExpand(id: string): void {
  expandedId.value = expandedId.value === id ? null : id
}

function deleteRecord(id: string): void {
  if (confirm('确定要删除这条预测记录吗？')) {
    predictionStore.deletePrediction(id)
    expandedId.value = null
  }
}

function exportRecord(record: Prediction): void {
  const data = [
    {
      '客户名称': record.customerName,
      '贷款金额': record.loanAmount,
      '风险评分': record.riskScore,
      '风险等级': getRiskLevelText(record.riskLevel),
      '债务收入比': `${(record.debtToIncomeRatio * 100).toFixed(1)}%`,
      '预测时间': formatDate(record.predictedAt)
    }
  ]

  const worksheet = XLSX.utils.json_to_sheet(data)
  const workbook = XLSX.utils.book_new()
  XLSX.utils.book_append_sheet(workbook, worksheet, '预测记录')
  XLSX.writeFile(workbook, `预测记录_${record.customerName}_${Date.now()}.xlsx`)
}

function exportAll(): void {
  const data = predictions.value.map(record => ({
    '客户名称': record.customerName,
    '贷款金额': record.loanAmount,
    '风险评分': record.riskScore,
    '风险等级': getRiskLevelText(record.riskLevel),
    '债务收入比': `${(record.debtToIncomeRatio * 100).toFixed(1)}%`,
    '信用评分': record.creditScoreNormalized.toFixed(1),
    '就业稳定性': record.employmentStability.toFixed(1),
    '预测时间': formatDate(record.predictedAt)
  }))

  const worksheet = XLSX.utils.json_to_sheet(data)
  const workbook = XLSX.utils.book_new()
  XLSX.utils.book_append_sheet(workbook, worksheet, '预测记录')
  XLSX.writeFile(workbook, `预测记录_全部_${Date.now()}.xlsx`)
}

function clearAllRecords(): void {
  if (confirm('确定要清空所有预测记录吗？此操作无法撤销！')) {
    predictions.value.forEach(p => predictionStore.deletePrediction(p.id))
  }
}
</script>

<style scoped>
.records-content {
  padding: 30px;
  animation: fadeIn 0.3s ease-out;
}

.records-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.records-header h2 {
  margin: 0;
  font-size: 28px;
  color: #333;
}

.header-actions {
  display: flex;
  gap: 15px;
  align-items: center;
}

.search-input {
  padding: 10px 15px;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  font-size: 14px;
  width: 250px;
  transition: all 0.3s;
}

.search-input:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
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

.filter-section {
  display: flex;
  gap: 20px;
  margin-bottom: 25px;
  padding: 15px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.filter-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.filter-group label {
  font-size: 13px;
  font-weight: 600;
  color: #333;
}

.filter-select {
  padding: 8px 12px;
  border: 1px solid #e0e0e0;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
  background: white;
  transition: all 0.3s;
}

.filter-select:focus {
  outline: none;
  border-color: #667eea;
}

.records-container {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  overflow: hidden;
  margin-bottom: 20px;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #999;
}

.records-table {
  display: flex;
  flex-direction: column;
}

.table-header {
  display: grid;
  grid-template-columns: 150px 150px 100px 100px 120px 160px 120px;
  gap: 0;
  padding: 15px;
  background: #f5f5f5;
  font-weight: 600;
  font-size: 13px;
  color: #333;
  border-bottom: 2px solid #e0e0e0;
}

.table-row {
  display: grid;
  grid-template-columns: 150px 150px 100px 100px 120px 160px 120px;
  gap: 0;
  padding: 15px;
  border-bottom: 1px solid #e0e0e0;
  align-items: center;
  transition: all 0.3s;
}

.table-row:hover {
  background: #f9f9f9;
}

.col {
  padding: 0 5px;
  font-size: 13px;
}

.name-text {
  font-weight: 600;
  color: #333;
}

.score-badge {
  display: inline-block;
  padding: 4px 8px;
  background: #667eea;
  color: white;
  border-radius: 4px;
  font-weight: 600;
  text-align: center;
  min-width: 40px;
}

.risk-badge {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
  color: white;
}

.risk-badge.risk-low {
  background: #4caf50;
}

.risk-badge.risk-medium {
  background: #ff9800;
}

.risk-badge.risk-high {
  background: #f44336;
}

.col-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
}

.action-btn {
  padding: 6px 10px;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
  background: transparent;
  transition: all 0.3s;
}

.detail-btn {
  background: #e3f2fd;
  color: #1976d2;
}

.detail-btn:hover {
  background: #1976d2;
  color: white;
}

.export-btn {
  background: #f3e5f5;
  color: #7b1fa2;
}

.export-btn:hover {
  background: #7b1fa2;
  color: white;
}

.delete-btn {
  background: #ffebee;
  color: #c62828;
}

.delete-btn:hover {
  background: #c62828;
  color: white;
}

.detail-expand {
  grid-column: 1 / -1;
  padding: 20px;
  background: #f5f5f5;
  border-top: 2px solid #e0e0e0;
  animation: slideDown 0.3s ease-out;
}

@keyframes slideDown {
  from {
    opacity: 0;
    max-height: 0;
  }
  to {
    opacity: 1;
    max-height: 500px;
  }
}

.detail-content {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.detail-section h4 {
  margin: 0 0 15px 0;
  font-size: 14px;
  color: #333;
  font-weight: 600;
}

.detail-items {
  display: flex;
  flex-direction: column;
  gap: 10px;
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

.label {
  color: #999;
  font-size: 12px;
}

.value {
  color: #333;
  font-weight: 600;
}

.value.code {
  font-family: monospace;
  font-size: 11px;
  background: white;
  padding: 2px 6px;
  border-radius: 3px;
  color: #667eea;
}

.factors-display {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.factor-bar {
  padding: 10px;
  background: white;
  border-radius: 6px;
}

.factor-info {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  margin-bottom: 6px;
}

.factor-name {
  font-weight: 600;
  color: #333;
}

.factor-value {
  color: #667eea;
  font-weight: 600;
}

.progress-bar {
  width: 100%;
  height: 6px;
  background: #e0e0e0;
  border-radius: 3px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
}

.batch-actions {
  display: flex;
  gap: 15px;
  justify-content: flex-end;
}

.batch-btn {
  padding: 12px 24px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s;
}

.export-all-btn {
  background: #4caf50;
  color: white;
}

.export-all-btn:hover {
  background: #45a049;
  transform: translateY(-2px);
}

.clear-all-btn {
  background: #f44336;
  color: white;
}

.clear-all-btn:hover {
  background: #da190b;
  transform: translateY(-2px);
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

@media (max-width: 1200px) {
  .table-header,
  .table-row {
    grid-template-columns: 120px 120px 80px 80px 100px 140px 100px;
  }
}

@media (max-width: 768px) {
  .detail-content {
    grid-template-columns: 1fr;
  }

  .header-actions {
    flex-direction: column;
    align-items: stretch;
  }

  .search-input {
    width: 100%;
  }

  .table-header,
  .table-row {
    grid-template-columns: 1fr;
    padding: 12px;
  }

  .col {
    padding: 5px 0;
  }

  .table-header {
    display: none;
  }

  .table-row {
    margin-bottom: 15px;
    border: 1px solid #e0e0e0;
    border-radius: 8px;
  }

  .col::before {
    content: attr(data-label);
    font-weight: 600;
    color: #999;
    display: inline-block;
    width: 100px;
  }
}
</style>
