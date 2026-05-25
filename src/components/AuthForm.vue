<template>
  <div class="auth-container">
    <div class="auth-card">
      <div class="auth-header">
        <div class="logo">
          <div class="logo-icon">📊</div>
          <h1>贷款风险预测系统</h1>
        </div>
      </div>

      <div class="auth-tabs">
        <button
          @click="mode = 'login'"
          :class="['tab', { active: mode === 'login' }]"
        >
          登录
        </button>
        <button
          @click="mode = 'register'"
          :class="['tab', { active: mode === 'register' }]"
        >
          注册
        </button>
      </div>

      <!-- 登录表单 -->
      <form v-if="mode === 'login'" @submit.prevent="handleLogin" class="auth-form">
        <div class="form-group">
          <label>用户名</label>
          <input
            v-model="form.username"
            type="text"
            placeholder="请输入用户名"
            required
          />
        </div>
        <div class="form-group">
          <label>密码</label>
          <input
            v-model="form.password"
            type="password"
            placeholder="请输入密码（至少6位）"
            minlength="6"
            required
          />
        </div>
        <button type="submit" class="submit-btn" :disabled="isSubmitting">登录</button>
        <div v-if="errorMessage" class="error-message">
          {{ errorMessage }}
        </div>
      </form>

      <!-- 注册表单 -->
      <form v-if="mode === 'register'" @submit.prevent="handleRegister" class="auth-form">
        <div class="form-group">
          <label>用户名</label>
          <input
            v-model="form.username"
            type="text"
            placeholder="请输入用户名"
            required
          />
        </div>
        <div class="form-group">
          <label>邮箱</label>
          <input
            v-model="form.email"
            type="email"
            placeholder="请输入邮箱"
            required
          />
        </div>
        <div class="form-group">
          <label>密码</label>
          <input
            v-model="form.password"
            type="password"
            placeholder="请输入密码（至少6位）"
            minlength="6"
            required
          />
        </div>
        <div class="form-group">
          <label>确认密码</label>
          <input
            v-model="form.confirmPassword"
            type="password"
            placeholder="请确认密码"
            minlength="6"
            required
          />
        </div>
        <button type="submit" class="submit-btn" :disabled="isSubmitting">注册</button>
        <div v-if="errorMessage" class="error-message">
          {{ errorMessage }}
        </div>
      </form>

      <div class="demo-hint">
        <p>💡 演示账号：用户名 admin / 密码 123456</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useAuthStore } from '../stores/authStore'

const authStore = useAuthStore()
const mode = ref<'login' | 'register'>('login')
const errorMessage = ref('')
const isSubmitting = ref(false)

const form = ref({
  username: '',
  password: '',
  email: '',
  confirmPassword: ''
})

async function handleLogin(): Promise<void> {
  errorMessage.value = ''
  if (!form.value.username || !form.value.password) {
    errorMessage.value = '请填写所有字段'
    return
  }

  isSubmitting.value = true
  const ok = await authStore.login(form.value.username, form.value.password)
  isSubmitting.value = false

  if (ok) {
    // 登录成功会触发父组件响应
  } else {
    errorMessage.value = '用户名或密码错误，或后端服务未启动'
  }
}

async function handleRegister(): Promise<void> {
  errorMessage.value = ''

  if (!form.value.username || !form.value.email || !form.value.password) {
    errorMessage.value = '请填写所有字段'
    return
  }

  if (form.value.password !== form.value.confirmPassword) {
    errorMessage.value = '两次密码不一致'
    return
  }

  if (form.value.password.length < 6) {
    errorMessage.value = '密码至少6位'
    return
  }

  isSubmitting.value = true
  const ok = await authStore.register(form.value.username, form.value.email, form.value.password)
  isSubmitting.value = false

  if (ok) {
    form.value = { username: '', password: '', email: '', confirmPassword: '' }
    mode.value = 'login'
  } else {
    errorMessage.value = '注册失败，用户名或邮箱可能已存在，或后端服务未启动'
  }
}
</script>

<style scoped>
.auth-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
  font-family: var(--font-sans);
}

.auth-card {
  width: 100%;
  max-width: 400px;
  background: white;
  border-radius: 16px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  overflow: hidden;
  animation: slideUp 0.5s ease-out;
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

.auth-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 40px 20px;
  text-align: center;
}

.logo {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 15px;
}

.logo-icon {
  font-size: 48px;
  animation: bounce 2s infinite;
}

@keyframes bounce {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-10px);
  }
}

.logo h1 {
  margin: 0;
  font-size: 24px;
  font-weight: 700;
}

.auth-tabs {
  display: flex;
  border-bottom: 1px solid #e0e0e0;
}

.tab {
  flex: 1;
  padding: 16px;
  border: none;
  background: transparent;
  cursor: pointer;
  font-size: 16px;
  font-weight: 600;
  color: #999;
  transition: all 0.3s;
  position: relative;
}

.tab.active {
  color: #667eea;
}

.tab.active::after {
  content: '';
  position: absolute;
  bottom: -1px;
  left: 0;
  right: 0;
  height: 3px;
  background: #667eea;
}

.auth-form {
  padding: 30px 20px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  font-size: 14px;
  font-weight: 600;
  color: #333;
  margin-bottom: 8px;
}

.form-group input {
  width: 100%;
  padding: 12px;
  border: 1px solid #e0e0e0;
  border-radius: 8px;
  font-size: 14px;
  transition: all 0.3s;
}

.form-group input:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.submit-btn {
  width: 100%;
  padding: 12px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  margin-top: 10px;
}

.submit-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
}

.submit-btn:active {
  transform: translateY(0);
}

.error-message {
  margin-top: 15px;
  padding: 12px;
  background: #ffebee;
  color: #c62828;
  border-radius: 8px;
  font-size: 14px;
  text-align: center;
}

.demo-hint {
  padding: 15px 20px;
  background: #f5f5f5;
  text-align: center;
  font-size: 13px;
  color: #666;
  border-top: 1px solid #e0e0e0;
}

.demo-hint p {
  margin: 0;
}

@media (max-width: 480px) {
  .auth-card {
    border-radius: 0;
  }

  .auth-header {
    padding: 30px 20px;
  }

  .logo h1 {
    font-size: 20px;
  }

  .auth-form {
    padding: 20px 15px;
  }
}
</style>
