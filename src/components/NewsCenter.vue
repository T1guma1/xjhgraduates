<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'

interface NewsItem {
  id: string
  title: string
  content: string
  timestamp: string
  source: string
  url: string
}

const newsList = ref<NewsItem[]>([])
const searchKeyword = ref('')
const isLoading = ref(false)
const error = ref('')
const activeTab = ref<'list' | 'search'>('list')
const searchResults = ref<NewsItem[]>([])
const lastUpdateTime = ref('')
const autoRefreshInterval = ref<number | null>(null)

// API基础URL
const API_BASE = 'http://localhost:8000'

// 加载新闻列表
async function loadNews() {
  isLoading.value = true
  error.value = ''
  
  try {
    const response = await fetch(`${API_BASE}/news/list?limit=20`)
    const data = await response.json()
    
    if (data.message === 'success') {
      newsList.value = data.items
      lastUpdateTime.value = new Date().toLocaleTimeString()
    } else {
      error.value = '无法加载新闻'
      newsList.value = []
    }
  } catch (err: any) {
    error.value = `错误: ${err.message}`
    newsList.value = []
  } finally {
    isLoading.value = false
  }
}

// 搜索新闻
async function searchNews() {
  if (!searchKeyword.value.trim()) {
    error.value = '请输入搜索关键词'
    return
  }
  
  isLoading.value = true
  error.value = ''
  
  try {
    const response = await fetch(
      `${API_BASE}/news/search?keyword=${encodeURIComponent(searchKeyword.value)}&limit=20`
    )
    const data = await response.json()
    
    if (data.message === 'success') {
      searchResults.value = data.items
      activeTab.value = 'search'
      
      if (data.count === 0) {
        error.value = `未找到关于"${searchKeyword.value}"的新闻`
      }
    } else {
      error.value = '搜索失败'
      searchResults.value = []
    }
  } catch (err: any) {
    error.value = `搜索错误: ${err.message}`
    searchResults.value = []
  } finally {
    isLoading.value = false
  }
}

// 刷新新闻
async function refreshNews() {
  isLoading.value = true
  error.value = ''
  
  try {
    const response = await fetch(`${API_BASE}/news/refresh`, { method: 'POST' })
    const data = await response.json()
    
    if (data.message === 'news_refreshed') {
      // 重新加载新闻列表
      await loadNews()
    } else {
      error.value = '刷新失败'
    }
  } catch (err: any) {
    error.value = `刷新错误: ${err.message}`
  } finally {
    isLoading.value = false
  }
}

// 打开新闻链接
function openNewsLink(url: string) {
  if (url && url !== '#') {
    window.open(url, '_blank')
  }
}

// 启用自动刷新
function enableAutoRefresh() {
  if (autoRefreshInterval.value) {
    clearInterval(autoRefreshInterval.value)
  }
  
  autoRefreshInterval.value = window.setInterval(() => {
    loadNews()
  }, 300000) // 每5分钟自动刷新
}

// 禁用自动刷新
function disableAutoRefresh() {
  if (autoRefreshInterval.value) {
    clearInterval(autoRefreshInterval.value)
    autoRefreshInterval.value = null
  }
}

// 计算显示的新闻列表
const displayNews = computed(() => {
  return activeTab.value === 'list' ? newsList.value : searchResults.value
})

// 清空搜索
function clearSearch() {
  searchKeyword.value = ''
  searchResults.value = []
  activeTab.value = 'list'
}

// 页面加载时获取新闻
onMounted(() => {
  loadNews()
})
</script>

<template>
  <div class="news-center">
    <div class="news-header">
      <div class="header-title">
        <h2>📰 新闻中心</h2>
        <p class="subtitle">财联社实时新闻 - 金融市场动态速览</p>
      </div>
      
      <div class="header-controls">
        <div class="search-box">
          <input
            v-model="searchKeyword"
            type="text"
            placeholder="搜索新闻关键词..."
            @keyup.enter="searchNews"
            class="search-input"
          />
          <button @click="searchNews" class="btn btn-search" :disabled="isLoading">
            🔍 搜索
          </button>
        </div>
        
        <button @click="refreshNews" class="btn btn-refresh" :disabled="isLoading">
          {{ isLoading ? '加载中...' : '🔄 刷新' }}
        </button>
      </div>
    </div>

    <!-- 标签页 -->
    <div class="tabs">
      <button
        @click="activeTab = 'list'"
        :class="['tab-btn', { active: activeTab === 'list' }]"
      >
        新闻列表
      </button>
      <button
        v-if="searchResults.length > 0"
        @click="activeTab = 'search'"
        :class="['tab-btn', { active: activeTab === 'search' }]"
      >
        搜索结果 ({{ searchResults.length }})
      </button>
    </div>

    <!-- 错误提示 -->
    <div v-if="error" class="error-message">
      ⚠️ {{ error }}
    </div>

    <!-- 加载状态 -->
    <div v-if="isLoading && displayNews.length === 0" class="loading">
      <div class="spinner"></div>
      <p>加载新闻中...</p>
    </div>

    <!-- 新闻列表 -->
    <div v-else-if="displayNews.length > 0" class="news-list">
      <div
        v-for="news in displayNews"
        :key="news.id"
        class="news-card"
        @click="openNewsLink(news.url)"
      >
        <div class="news-header-card">
          <div class="news-title">{{ news.title }}</div>
          <div class="news-time">{{ news.timestamp }}</div>
        </div>
        
        <div class="news-content">
          {{ news.content }}
        </div>
        
        <div class="news-footer">
          <span class="news-source">{{ news.source }}</span>
          <span class="news-link" v-if="news.url && news.url !== '#'">
            查看原文 →
          </span>
        </div>
      </div>
    </div>

    <!-- 空状态 -->
    <div v-else class="empty-state">
      <p>📭 没有找到相关新闻</p>
      <button @click="clearSearch" v-if="activeTab === 'search'" class="btn btn-secondary">
        返回新闻列表
      </button>
    </div>

    <!-- 最后更新时间 -->
    <div v-if="lastUpdateTime && activeTab === 'list'" class="update-time">
      最后更新: {{ lastUpdateTime }}
    </div>
  </div>
</template>

<style scoped>
.news-center {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  padding: 20px;
  border-radius: 10px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  overflow-y: auto;
}

.news-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.header-title {
  flex: 1;
  min-width: 200px;
}

.header-title h2 {
  margin: 0;
  font-size: 28px;
  color: #2c3e50;
  font-weight: 600;
}

.subtitle {
  margin: 5px 0 0 0;
  color: #7f8c8d;
  font-size: 14px;
}

.header-controls {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.search-box {
  display: flex;
  gap: 5px;
  flex: 1;
  min-width: 250px;
}

.search-input {
  flex: 1;
  padding: 10px 15px;
  border: 1px solid #ddd;
  border-radius: 5px;
  font-size: 14px;
  background: white;
  transition: all 0.3s ease;
}

.search-input:focus {
  outline: none;
  border-color: #3498db;
  box-shadow: 0 0 5px rgba(52, 152, 219, 0.3);
}

.btn {
  padding: 10px 20px;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  font-weight: 500;
  font-size: 14px;
  transition: all 0.3s ease;
}

.btn-search {
  background: #3498db;
  color: white;
}

.btn-search:hover:not(:disabled) {
  background: #2980b9;
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(52, 152, 219, 0.3);
}

.btn-refresh {
  background: #2ecc71;
  color: white;
}

.btn-refresh:hover:not(:disabled) {
  background: #27ae60;
  transform: translateY(-2px);
  box-shadow: 0 4px 8px rgba(46, 204, 113, 0.3);
}

.btn-secondary {
  background: #95a5a6;
  color: white;
  margin-top: 20px;
}

.btn-secondary:hover {
  background: #7f8c8d;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.tabs {
  display: flex;
  gap: 10px;
  margin-bottom: 15px;
  border-bottom: 2px solid rgba(0, 0, 0, 0.1);
}

.tab-btn {
  padding: 10px 20px;
  background: transparent;
  border: none;
  border-bottom: 3px solid transparent;
  cursor: pointer;
  font-weight: 500;
  color: #7f8c8d;
  transition: all 0.3s ease;
}

.tab-btn.active {
  color: #3498db;
  border-bottom-color: #3498db;
}

.tab-btn:hover {
  color: #3498db;
}

.error-message {
  background: #ffe0e0;
  border-left: 4px solid #e74c3c;
  color: #c0392b;
  padding: 12px 15px;
  border-radius: 5px;
  margin-bottom: 15px;
  font-size: 14px;
}

.loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 15px;
  padding: 40px 20px;
  color: #7f8c8d;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid rgba(52, 152, 219, 0.1);
  border-top-color: #3498db;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.news-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 15px;
  flex: 1;
  overflow-y: auto;
}

.news-card {
  background: white;
  border-radius: 8px;
  padding: 15px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.news-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 6px 12px rgba(0, 0, 0, 0.15);
}

.news-header-card {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 10px;
}

.news-title {
  font-size: 16px;
  font-weight: 600;
  color: #2c3e50;
  line-height: 1.4;
  flex: 1;
  word-break: break-word;
}

.news-time {
  font-size: 12px;
  color: #95a5a6;
  white-space: nowrap;
}

.news-content {
  font-size: 13px;
  color: #7f8c8d;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  margin-top: 5px;
}

.news-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: auto;
  padding-top: 10px;
  border-top: 1px solid #ecf0f1;
  font-size: 12px;
}

.news-source {
  background: #ecf0f1;
  color: #2c3e50;
  padding: 2px 8px;
  border-radius: 3px;
  font-weight: 500;
}

.news-link {
  color: #3498db;
  font-weight: 500;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  color: #95a5a6;
  text-align: center;
}

.empty-state p {
  font-size: 18px;
  margin-bottom: 20px;
}

.update-time {
  text-align: center;
  color: #95a5a6;
  font-size: 12px;
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px solid rgba(0, 0, 0, 0.1);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .news-header {
    flex-direction: column;
    align-items: stretch;
  }

  .header-controls {
    flex-direction: column;
  }

  .search-box {
    flex-direction: column;
  }

  .news-list {
    grid-template-columns: 1fr;
  }

  .header-title h2 {
    font-size: 24px;
  }
}
</style>
