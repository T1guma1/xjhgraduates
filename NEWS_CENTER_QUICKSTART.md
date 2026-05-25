# 🚀 新闻中心快速启动指南

## 快速开始（3步）

### 步骤 1️⃣: 安装依赖

**后端依赖**
```bash
cd "d:\research\xjhgraduate\give-me-some-credit-master\Give me some credit"
pip install -r requirements.txt
```

新增的依赖包：
- `requests` - HTTP 请求库
- `beautifulsoup4` - HTML 解析
- `python-openai` - LLM 支持

**前端依赖**
```bash
cd d:\research\xjhgraduate
npm install
```

---

### 步骤 2️⃣: 启动后端服务

```bash
cd "d:\research\xjhgraduate\give-me-some-credit-master\Give me some credit"
python serve.py
```

**预期输出:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

---

### 步骤 3️⃣: 启动前端应用

在新的终端窗口中执行：
```bash
cd d:\research\xjhgraduate
npm run dev
```

**预期输出:**
```
  VITE v4.x.x  ready in xxx ms

  ➜  Local:   http://localhost:5173/
  ➜  press h to show help
```

---

## 📱 使用新闻中心

1. **打开应用**
   - 访问 http://localhost:5173
   - 使用默认账户登录：
     - 用户名: `admin`
     - 密码: `123456`

2. **进入新闻中心**
   - 点击左侧菜单栏中的 **📰 新闻中心**

3. **浏览新闻**
   - 查看财联社最新新闻列表
   - 点击新闻卡片可打开原文链接

4. **搜索新闻**
   - 在搜索框输入关键词
   - 点击🔍搜索按钮
   - 查看搜索结果

5. **刷新新闻**
   - 点击🔄刷新按钮获取最新新闻
   - 自动更新缓存

---

## 🧪 API 测试

### 使用 cURL 测试

**获取新闻列表**
```bash
curl http://localhost:8000/news/list?limit=10
```

**搜索新闻**
```bash
curl "http://localhost:8000/news/search?keyword=股票&limit=10"
```

**手动刷新**
```bash
curl -X POST http://localhost:8000/news/refresh
```

### 使用 Postman 或 Insomnia 测试

1. 新建 GET 请求：`http://localhost:8000/news/list`
2. 新建 GET 请求：`http://localhost:8000/news/search?keyword=基金`
3. 新建 POST 请求：`http://localhost:8000/news/refresh`

---

## ✨ 功能演示

### 场景 1: 浏览最新金融新闻
```
1. 登录 → 点击新闻中心
2. 自动加载最新20条新闻
3. 浏览新闻标题和摘要
4. 点击卡片查看完整内容（转到财联社官网）
```

### 场景 2: 搜索特定主题的新闻
```
1. 在搜索框输入：例如"央行"
2. 点击🔍搜索按钮
3. 查看相关新闻结果
4. 点击标签切换回全部新闻
```

### 场景 3: 获取最新数据
```
1. 点击🔄刷新按钮
2. 系统清除缓存
3. 从财联社重新获取最新新闻
4. 更新显示，显示"最后更新"时间
```

---

## 📊 后端 API 详解

### 1. GET /news/list
获取新闻列表

**参数:**
| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| limit | int | 20 | 返回新闻条数，最多100 |

**响应示例:**
```json
{
  "message": "success",
  "items": [
    {
      "id": "news_0_1234567890",
      "title": "央行今日公开市场操作，投放流动性",
      "content": "中国人民银行今日进行7天期逆回购操作，金额500亿元...",
      "timestamp": "14:30",
      "source": "财联社",
      "url": "https://www.cls.cn/telegraph/item/xxxxx"
    }
  ],
  "count": 20,
  "timestamp": "2024-01-20T14:30:00",
  "source": "财联社电报"
}
```

### 2. GET /news/search
搜索新闻

**参数:**
| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| keyword | str | - | 搜索关键词（必需） |
| limit | int | 20 | 返回结果数量 |

**响应示例:**
```json
{
  "message": "success",
  "items": [...],
  "keyword": "股票",
  "count": 5
}
```

### 3. POST /news/refresh
刷新新闻缓存

**无参数**

**响应示例:**
```json
{
  "message": "news_refreshed",
  "newsCount": 20
}
```

---

## 🔧 常见问题

### Q: 为什么新闻加载很慢？
**A:** 第一次加载需要爬取财联社数据，建议等待15-30秒。后续查询会使用30分钟缓存，速度会很快。

### Q: 搜索功能不工作？
**A:** 
- 确保后端服务正常运行
- 检查关键词是否正确
- 尝试点击新闻列表标签查看全部新闻

### Q: 新闻列表为空？
**A:**
- 检查网络连接
- 确保能访问 https://www.cls.cn
- 点击刷新按钮重试
- 查看浏览器控制台是否有错误信息

### Q: 如何修改缓存时间？
**A:** 编辑后端 `serve.py`，找到 `NewsCache.__init__` 方法：
```python
def __init__(self):
    self.cache = None
    self.last_update = None
    self.cache_duration = 1800  # 改为你需要的秒数，例如600表示10分钟
```

### Q: 如何添加其他新闻源？
**A:** 修改 `fetch_cls_news()` 函数，添加其他网站的爬虫逻辑。

---

## 📋 测试清单

在正式使用前，请确认以下功能工作正常：

- [ ] 后端启动成功
- [ ] 前端启动成功
- [ ] 可以登录应用
- [ ] 新闻中心菜单项可见
- [ ] 可以打开新闻中心
- [ ] 新闻列表能加载
- [ ] 可以搜索新闻
- [ ] 刷新按钮工作
- [ ] 点击新闻可打开链接

---

## 🎯 下一步

功能已完成！你现在可以：

1. ✅ 在 LRP 系统中查看实时金融新闻
2. ✅ 搜索感兴趣的新闻主题
3. ✅ 访问原始新闻源获取完整内容
4. ✅ 追踪市场动态和政策信息

---

## 💬 获取支持

如遇问题，请检查：

1. **后端日志** - 查看 `serve.py` 运行窗口的错误信息
2. **前端日志** - 按 F12 打开开发者工具，查看 Console 标签
3. **网络连接** - 确保能访问财联社网站
4. **依赖版本** - 运行 `pip list` 确认所有依赖已安装

---

**祝你使用愉快！** 📰✨

