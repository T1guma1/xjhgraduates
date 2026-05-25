# 大模型审批意见生成功能 - 快速启动指南

## 📋 概述

这个功能集成了通义千问大模型，用于智能生成信贷审批意见。基于客户的风险评分、客户画像和银行的风控策略，AI能够生成专业的审批建议。

## 🚀 快速开始（5分钟）

### 1️⃣ 获取API密钥

访问[阿里云通义千问官网](https://help.aliyun.com/zh/dashscope/)获取API密钥。

### 2️⃣ 设置环境变量

**Windows (PowerShell):**
```powershell
$env:QWEN_API_KEY = "sk-9c9c8099f03c4feabae34fd6f61e7b6f"
$env:QWEN_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
$env:QWEN_MODEL = "deepseek-r1-0528"
```

**Windows (CMD):**
```cmd
set QWEN_API_KEY=sk-9c9c8099f03c4feabae34fd6f61e7b6f
set QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
set QWEN_MODEL=deepseek-r1-0528
```

**Linux/Mac (Bash):**
```bash
export QWEN_API_KEY="sk-9c9c8099f03c4feabae34fd6f61e7b6f"
export QWEN_BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1"
export QWEN_MODEL="deepseek-r1-0528"
```

### 3️⃣ 安装依赖

```bash
# 安装OpenAI库
pip install openai

# 或一次性安装所有依赖
pip install openai fastapi uvicorn mysql-connector-python joblib numpy
```

### 4️⃣ 启动后端服务

```bash
cd "d:\research\xjhgraduate\give-me-some-credit-master\Give me some credit"
python serve.py
```

访问 http://localhost:8000/docs 查看API文档

### 5️⃣ 前端集成（可选）

将 `ApprovalOpinionGenerator.vue` 组件导入到您的Vue应用中：

```javascript
// 在App.vue中导入组件
import ApprovalOpinionGenerator from './components/ApprovalOpinionGenerator.vue'

export default {
  components: {
    ApprovalOpinionGenerator
  }
}
```

## 📝 使用示例

### Python调用

```python
import requests

# API地址
api_url = "http://localhost:8000/workflow/generate-approval-opinion-sync"

# 请求数据
data = {
    "customerId": "CUST001",
    "customerName": "张三",
    "loanAmount": 500000,
    "riskScore": 75,
    "riskLevel": "high",
    "customerProfile": {
        "age": 45,
        "credit_history": "曾有30-59天逾期记录",
        "debt_ratio": 0.65,
        "monthly_income": 8000
    },
    "riskControlStrategy": "高风险客户需提供房产担保"
}

# 发送请求
response = requests.post(api_url, json=data)
result = response.json()

# 输出审批意见
print("审批意见:")
print(result['opinion'])
```

### cURL调用

```bash
curl -X POST http://localhost:8000/workflow/generate-approval-opinion-sync \
  -H "Content-Type: application/json" \
  -d '{
    "customerId": "CUST001",
    "customerName": "张三",
    "loanAmount": 500000,
    "riskScore": 75,
    "riskLevel": "high",
    "customerProfile": {
      "age": 45,
      "credit_history": "曾有30-59天逾期记录",
      "debt_ratio": 0.65,
      "monthly_income": 8000
    },
    "riskControlStrategy": "高风险客户需提供房产担保"
  }'
```

### JavaScript调用

```javascript
async function generateApprovalOpinion() {
  const response = await fetch('http://localhost:8000/workflow/generate-approval-opinion-sync', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      customerId: 'CUST001',
      customerName: '张三',
      loanAmount: 500000,
      riskScore: 75,
      riskLevel: 'high',
      customerProfile: {
        age: 45,
        credit_history: '曾有30-59天逾期记录',
        debt_ratio: 0.65,
        monthly_income: 8000
      },
      riskControlStrategy: '高风险客户需提供房产担保'
    })
  });

  const result = await response.json();
  console.log('审批意见:', result.opinion);
}
```

## 🎯 API端点详解

### 端点1：流式生成 (推荐用于实时显示)
```
POST /workflow/generate-approval-opinion
内容类型: text/plain (流式)
```

### 端点2：同步生成 (推荐用于前端)
```
POST /workflow/generate-approval-opinion-sync
内容类型: application/json
```

## 📊 工作流集成

```
风险预测 (/predict)
    ↓
创建审批记录 (/workflow/approvals)
    ↓
生成AI意见 (/workflow/generate-approval-opinion-sync) ← 新功能
    ↓
审批专家审批 (/workflow/approvals/{id})
    ↓
审计日志记录 (/workflow/audit-logs)
```

## 🔧 常见问题

### Q: API密钥无效怎么办？
**A:** 
1. 检查密钥是否正确复制
2. 访问阿里云控制台确认密钥是否有效
3. 检查API余额是否充足

### Q: 如何修改生成的意见提示词？
**A:** 编辑 `serve.py` 中的 `prompt` 变量，修改提示词内容：
```python
prompt = f"""
请根据以下信息，模拟信贷审批专家，给出初步的审批意见。
...
"""
```

### Q: 如何支持多种语言？
**A:** 在请求中添加语言参数，修改提示词即可：
```python
prompt = f"Please analyze the following credit application in English: ..."
```

### Q: 如何提高生成速度？
**A:** 
1. 使用流式端点而不是同步端点
2. 减少 `max_tokens` 参数
3. 使用更快的模型（如qwen-turbo）

## 📚 完整API参考

### 请求参数

| 参数 | 类型 | 必需 | 说明 | 示例 |
|------|------|------|------|------|
| `customerId` | string | ✓ | 客户ID | "CUST001" |
| `customerName` | string | ✓ | 客户名称 | "张三" |
| `loanAmount` | number | ✓ | 贷款金额 | 500000 |
| `riskScore` | number | ✓ | 风险评分(0-100) | 75 |
| `riskLevel` | string | ✓ | 风险等级 | "high" |
| `customerProfile` | object | ✓ | 客户画像 | {...} |
| `riskControlStrategy` | string | - | 风控策略 | "高风险需担保" |
| `model` | string | - | 模型名称 | "deepseek-r1-0528" |

### 响应示例

**成功响应：**
```json
{
  "message": "approval_opinion_generated",
  "customerId": "CUST001",
  "customerName": "张三",
  "riskScore": 75,
  "riskLevel": "high",
  "opinion": "根据客户张三的信息分析...",
  "model": "deepseek-r1-0528"
}
```

**错误响应：**
```json
{
  "error": "Missing QWEN_API_KEY environment variable"
}
```

## 🔐 安全建议

1. **不要在代码中硬编码密钥**
   ```python
   # ❌ 不推荐
   api_key = "sk-xxxxx"
   
   # ✓ 推荐
   api_key = os.getenv("QWEN_API_KEY")
   ```

2. **使用HTTPS连接**
   ```python
   base_url = "https://dashscope.aliyuncs.com/compatible-mode/v1"
   ```

3. **验证所有输入**
   ```python
   if not 0 <= risk_score <= 100:
       raise ValueError("Invalid risk score")
   ```

4. **记录审计信息**
   ```python
   write_audit_log(
       actor="user123",
       module_name="approval_opinion",
       action="GENERATE_OPINION",
       detail=f"Generated opinion for {customer_name}"
   )
   ```

## 📈 性能优化

### 1. 缓存常见意见
```python
from functools import lru_cache

@lru_cache(maxsize=256)
def get_cached_opinion(risk_level: str) -> str:
    # 相同风险等级的意见可以缓存
    pass
```

### 2. 异步处理
```python
@app.post("/workflow/generate-opinion-async")
async def generate_async(req: GenerateApprovalOpinionRequest):
    # 使用异步避免阻塞
    result = await asyncio.to_thread(generate_opinion, req)
    return result
```

### 3. 批量处理
```python
def batch_generate(customers: List[dict]):
    for customer in customers:
        yield generate_opinion_sync(customer)
```

## 🎓 下一步

1. ✅ 阅读完整的 [APPROVAL_OPINION_GUIDE.md](APPROVAL_OPINION_GUIDE.md)
2. ✅ 运行演示脚本 `demo_approval_opinion.py`
3. ✅ 将组件集成到前端应用
4. ✅ 自定义提示词和业务规则
5. ✅ 监控和优化性能

## 📞 支持和反馈

如有问题，请：
1. 检查错误日志
2. 查阅API文档：http://localhost:8000/docs
3. 参考演示代码：`demo_approval_opinion.py`
4. 联系技术支持

## 📄 相关文件

- `serve.py` - 后端FastAPI服务
- `demo_approval_opinion.py` - 演示脚本
- `ApprovalOpinionGenerator.vue` - 前端组件
- `APPROVAL_OPINION_GUIDE.md` - 完整文档

---

**祝您使用愉快！** 🎉
