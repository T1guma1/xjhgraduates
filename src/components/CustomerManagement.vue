<template>
  <div class="customers-content">
    <div class="customers-header">
      <h2>客户管理</h2>
      <div class="header-actions">
        <input
          v-model="searchQuery"
          type="text"
          placeholder="搜索客户..."
          class="search-input"
        />
        <button @click="showAddForm = true" class="add-btn">+ 新增客户</button>
        <button @click="emit('back')" class="back-btn">← 返回</button>
      </div>
    </div>

    <!-- 新增/编辑表单 -->
    <div v-if="showAddForm" class="form-modal">
      <div class="form-overlay" @click="showAddForm = false"></div>
      <div class="form-box">
        <div class="form-header">
          <h3>{{ editingId ? '编辑客户' : '新增客户' }}</h3>
          <button @click="showAddForm = false" class="close-btn">✕</button>
        </div>
        <form @submit.prevent="handleSaveCustomer" class="customer-form">
          <div class="form-row">
            <div class="form-group">
              <label>姓名 *</label>
              <input v-model="formData.name" type="text" required />
            </div>
            <div class="form-group">
              <label>电话 *</label>
              <input v-model="formData.phone" type="tel" required />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>邮箱 *</label>
              <input v-model="formData.email" type="email" required />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>年贷款额（元）*</label>
              <input v-model.number="formData.loanAmount" type="number" required />
            </div>
            <div class="form-group">
              <label>月收入（元）*</label>
              <input v-model.number="formData.monthlyIncome" type="number" required />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>信用评分（0-800）*</label>
              <input v-model.number="formData.creditScore" type="number" min="0" max="800" required />
            </div>
            <div class="form-group">
              <label>就业年限 *</label>
              <input v-model.number="formData.employmentYears" type="number" required />
            </div>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label>现有债务（元）*</label>
              <input v-model.number="formData.existingDebts" type="number" required />
            </div>
          </div>

          <div class="form-actions">
            <button type="submit" class="submit-btn">保存</button>
            <button type="button" @click="showAddForm = false" class="cancel-btn">取消</button>
          </div>
        </form>
      </div>
    </div>

    <!-- 客户列表 -->
    <div class="customers-container">
      <div v-if="filteredCustomers.length === 0" class="empty-state">
        <p>暂无客户</p>
      </div>
      <div v-else class="customers-grid">
        <div
          v-for="customer in filteredCustomers"
          :key="customer.id"
          class="customer-card"
        >
          <div class="card-header">
            <h3>{{ customer.name }}</h3>
            <div class="card-actions">
              <button
                @click="editCustomer(customer.id)"
                class="card-btn edit-btn"
                title="编辑"
              >
                ✏️
              </button>
              <button
                @click="deleteCustomer(customer.id)"
                class="card-btn delete-btn"
                title="删除"
              >
                🗑️
              </button>
            </div>
          </div>

          <div class="card-body">
            <div class="info-row">
              <span class="label">电话</span>
              <span class="value">{{ customer.phone }}</span>
            </div>
            <div class="info-row">
              <span class="label">邮箱</span>
              <span class="value">{{ customer.email }}</span>
            </div>
            <div class="info-row">
              <span class="label">年贷款额</span>
              <span class="value">¥{{ customer.loanAmount.toLocaleString() }}</span>
            </div>
            <div class="info-row">
              <span class="label">月收入</span>
              <span class="value">¥{{ customer.monthlyIncome.toLocaleString() }}</span>
            </div>
            <div class="info-row">
              <span class="label">信用评分</span>
              <span class="value credit-score">{{ customer.creditScore }}/800</span>
            </div>
            <div class="info-row">
              <span class="label">就业年限</span>
              <span class="value">{{ customer.employmentYears }}年</span>
            </div>
            <div class="info-row">
              <span class="label">现有债务</span>
              <span class="value">¥{{ customer.existingDebts.toLocaleString() }}</span>
            </div>
          </div>

          <div class="card-footer">
            <button @click="predictForCustomer(customer.id)" class="card-predict-btn">
              🎯 为此客户预测
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useCustomerStore } from '../stores/customerStore'

const emit = defineEmits<{
  back: []
  predictCustomer: [customerId: string]
}>()

const customerStore = useCustomerStore()
const customers = computed(() => customerStore.customers)

const searchQuery = ref('')
const showAddForm = ref(false)
const editingId = ref<string | null>(null)

const formData = ref({
  name: '',
  phone: '',
  email: '',
  loanAmount: 0,
  monthlyIncome: 0,
  creditScore: 600,
  employmentYears: 0,
  existingDebts: 0
})

const filteredCustomers = computed(() => {
  return customers.value.filter(c =>
    c.name.toLowerCase().includes(searchQuery.value.toLowerCase()) ||
    c.phone.includes(searchQuery.value) ||
    c.email.toLowerCase().includes(searchQuery.value.toLowerCase())
  )
})

function editCustomer(id: string): void {
  const customer = customerStore.getCustomerById(id)
  if (customer) {
    editingId.value = id
    formData.value = {
      name: customer.name,
      phone: customer.phone,
      email: customer.email,
      loanAmount: customer.loanAmount,
      monthlyIncome: customer.monthlyIncome,
      creditScore: customer.creditScore,
      employmentYears: customer.employmentYears,
      existingDebts: customer.existingDebts
    }
    showAddForm.value = true
  }
}

function handleSaveCustomer(): void {
  if (editingId.value) {
    customerStore.updateCustomer(editingId.value, formData.value)
  } else {
    customerStore.addCustomer(
      formData.value.name,
      formData.value.phone,
      formData.value.email,
      formData.value.loanAmount,
      formData.value.monthlyIncome,
      formData.value.creditScore,
      formData.value.employmentYears,
      formData.value.existingDebts
    )
  }
  resetForm()
}

function resetForm(): void {
  editingId.value = null
  showAddForm.value = false
  formData.value = {
    name: '',
    phone: '',
    email: '',
    loanAmount: 0,
    monthlyIncome: 0,
    creditScore: 600,
    employmentYears: 0,
    existingDebts: 0
  }
}

function deleteCustomer(id: string): void {
  if (confirm('确定要删除该客户吗？')) {
    customerStore.deleteCustomer(id)
  }
}

function predictForCustomer(customerId: string): void {
  emit('predictCustomer', customerId)
}
</script>

<style scoped>
.customers-content {
  padding: 30px;
  animation: fadeIn 0.3s ease-out;
}

.customers-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.customers-header h2 {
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

.add-btn {
  padding: 10px 20px;
  background: #4caf50;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s;
}

.add-btn:hover {
  background: #45a049;
  transform: translateY(-2px);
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

/* 表单模态 */
.form-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  animation: fadeIn 0.3s ease-out;
}

.form-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
}

.form-box {
  position: relative;
  background: white;
  border-radius: 12px;
  max-width: 600px;
  width: 90%;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  animation: slideUp 0.3s ease-out;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.form-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #e0e0e0;
}

.form-header h3 {
  margin: 0;
  color: #333;
}

.close-btn {
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: #999;
  transition: all 0.3s;
}

.close-btn:hover {
  color: #333;
}

.customer-form {
  padding: 20px;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 15px;
  margin-bottom: 15px;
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

.form-group input {
  padding: 10px 12px;
  border: 1px solid #e0e0e0;
  border-radius: 6px;
  font-size: 14px;
  transition: all 0.3s;
}

.form-group input:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.form-actions {
  display: flex;
  gap: 15px;
  margin-top: 25px;
  padding-top: 20px;
  border-top: 1px solid #e0e0e0;
}

.submit-btn {
  flex: 1;
  padding: 12px;
  background: #667eea;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s;
}

.submit-btn:hover {
  background: #764ba2;
}

.cancel-btn {
  flex: 1;
  padding: 12px;
  background: #f0f0f0;
  color: #333;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s;
}

.cancel-btn:hover {
  background: #e0e0e0;
}

/* 客户列表 */
.customers-container {
  min-height: 300px;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #999;
}

.customers-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.customer-card {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  overflow: hidden;
  transition: all 0.3s;
  display: flex;
  flex-direction: column;
}

.customer-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 12px 24px rgba(0, 0, 0, 0.15);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.card-header h3 {
  margin: 0;
  font-size: 16px;
}

.card-actions {
  display: flex;
  gap: 8px;
}

.card-btn {
  background: rgba(255, 255, 255, 0.2);
  border: none;
  border-radius: 6px;
  cursor: pointer;
  padding: 6px 10px;
  font-size: 14px;
  transition: all 0.3s;
}

.card-btn:hover {
  background: rgba(255, 255, 255, 0.3);
}

.card-body {
  flex: 1;
  padding: 15px;
}

.info-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid #f0f0f0;
  font-size: 13px;
}

.info-row:last-child {
  border-bottom: none;
}

.label {
  color: #999;
  font-weight: 500;
}

.value {
  color: #333;
  font-weight: 600;
}

.credit-score {
  background: #e3f2fd;
  color: #1976d2;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}

.card-footer {
  padding: 15px;
  border-top: 1px solid #f0f0f0;
}

.card-predict-btn {
  width: 100%;
  padding: 10px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s;
}

.card-predict-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 16px rgba(102, 126, 234, 0.3);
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
  .customers-grid {
    grid-template-columns: 1fr;
  }

  .header-actions {
    flex-direction: column;
    align-items: stretch;
    width: 100%;
  }

  .search-input {
    width: 100%;
  }

  .form-row {
    grid-template-columns: 1fr;
  }
}
</style>
