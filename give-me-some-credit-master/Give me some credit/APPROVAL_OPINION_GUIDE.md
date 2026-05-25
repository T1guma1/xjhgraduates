# 大模型审批意见生成功能说明

## 功能概述

本功能添加了AI驱动的审批意见生成系统，可以根据客户的风险评分、客户画像和银行的风控策略，使用大模型（通义千问/Qwen）智能生成信贷审批意见。

## 核心特性

### 1. **风险分析**
   - 集成风险评分模型的结果
   - 支持多个风险等级（low/medium/high）
   - 基于客户历史数据进行评估

### 2. **智能推理**
   - 使用OpenAI兼容API调用通义千问模型
   - 支持流式和同步两种调用方式
   - 支持自定义模型选择

### 3. **审批意见生成**
   - 生成明确的审批结论（批准/有条件批准/拒贷）
   - 提供详细的理由说明
   - 明确指出条件要求和建议

### 4. **审计追踪**
   - 所有审批意见生成操作都被记录在审计日志中
   - 便于事后追踪和合规性检查

## 新增API端点

### 1. POST `/workflow/generate-approval-opinion` (流式)

**描述：** 流式生成审批意见，实时返回生成过程

**请求格式：**
```json
{
  "customerId": "CUST001",
  "customerName": "张三",
  "loanAmount": 500000,
  "riskScore": 75,
  "riskLevel": "high",
  "customerProfile": {
    "age": 45,
    "credit_history": "曾有30-59天逾期记录",
    "debt_ratio": 0.65,
    "monthly_income": 8000,
    "open_credit_lines": 5,
    "late_payment_times": 2,
    "real_estate_loans": 1,
    "employment_length": "5年"
  },
  "riskControlStrategy": "高风险客户需提供房产或其他资产作为担保",
  "model": "deepseek-r1-0528"
}
```

**响应格式：** 纯文本流（text/plain）

**示例响应：**
```
根据客户张三的信息分析，建议有条件批准。

理由如下：
1. 风险评分较高（75分），客户有30-59天逾期记录，显示信用行为存在一定问题
2. 但是，客户月收入8000元，能够覆盖贷款利息支付
3. 客户已有1笔房产贷款，说明有不动产资产

建议条件：
- 要求提供房产作为担保
- 贷款利率上浮20%
- 首付比例提高至40%
```

### 2. POST `/workflow/generate-approval-opinion-sync` (同步)

**描述：** 同步生成审批意见，返回完整结果（推荐用于前端调用）

**请求格式：** 同上

**响应格式：**
```json
{
  "message": "approval_opinion_generated",
  "customerId": "CUST001",
  "customerName": "张三",
  "riskScore": 75,
  "riskLevel": "high",
  "opinion": "根据客户张三的信息分析，建议有条件批准...",
  "model": "deepseek-r1-0528"
}
```

## 配置说明

### 环境变量

| 变量名 | 说明 | 示例值 | 是否必需 |
|--------|------|--------|---------|
| `QWEN_API_KEY` | 通义千问API密钥 | `sk-xxxxxxxxxxxx` | ✓ 必需 |
| `QWEN_BASE_URL` | API基础URL | `https://dashscope.aliyuncs.com/compatible-mode/v1` | 可选 |
| `QWEN_MODEL` | 使用的模型名称 | `deepseek-r1-0528` | 可选 |

### 设置方式

**Linux/Mac:**
```bash
export QWEN_API_KEY=sk-9c9c8099f03c4feabae34fd6f61e7b6f
export QWEN_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
export QWEN_MODEL=deepseek-r1-0528
```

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

## 依赖安装

```bash
# 安装OpenAI库（用于调用通义千问）
pip install openai

# 或使用requirements.txt
pip install -r requirements.txt
```

**requirements.txt 示例：**
```
openai>=1.0.0
fastapi>=0.100.0
uvicorn>=0.23.0
mysql-connector-python>=8.0.0
joblib>=1.3.0
numpy>=1.24.0
```

## 使用示例

### Python调用（使用demo脚本）

```bash
# 1. 设置环境变量
export QWEN_API_KEY=sk-your-api-key

# 2. 启动FastAPI服务器
python serve.py

# 3. 在另一个终端运行演示脚本
python demo_approval_opinion.py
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
    "riskControlStrategy": "高风险客户需提供房产或其他资产作为担保"
  }'
```

### JavaScript/TypeScript调用（前端）

```javascript
// 同步方式调用
async function generateApprovalOpinion(customerData) {
  try {
    const response = await fetch('http://localhost:8000/workflow/generate-approval-opinion-sync', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(customerData)
    });

    const result = await response.json();
    console.log('审批意见:', result.opinion);
    return result;
  } catch (error) {
    console.error('生成审批意见失败:', error);
  }
}

// 流式方式调用
async function generateApprovalOpinionStream(customerData) {
  try {
    const response = await fetch('http://localhost:8000/workflow/generate-approval-opinion', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(customerData)
    });

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      
      const chunk = decoder.decode(value);
      console.log('收到内容:', chunk);
    }
  } catch (error) {
    console.error('生成审批意见失败:', error);
  }
}
```

## 代码结构

### 新增的数据模型

```python
class GenerateApprovalOpinionRequest(BaseModel):
    """生成审批意见的请求数据模型"""
    customerId: str                    # 客户ID
    customerName: str                  # 客户名称
    loanAmount: float                  # 贷款金额
    riskScore: int                     # 风险评分 (0-100)
    riskLevel: str                     # 风险等级 (low/medium/high)
    customerProfile: dict              # 客户画像信息
    riskControlStrategy: str           # 银行的风控策略
    model: str = "deepseek-r1-0528"   # 指定使用的模型
```

### 核心函数

```python
# 流式生成审批意见
@app.post("/workflow/generate-approval-opinion")
def generate_approval_opinion(req: GenerateApprovalOpinionRequest)

# 同步生成审批意见
@app.post("/workflow/generate-approval-opinion-sync")
def generate_approval_opinion_sync(req: GenerateApprovalOpinionRequest)

# 格式化客户画像信息
def _format_customer_profile(profile: dict) -> str
```

## 工作流集成

### 典型使用流程

```
1. 前端提交客户申请信息
   ↓
2. 后端调用风险预测API (/predict)
   ↓
3. 后端创建审批记录 (/workflow/approvals)
   ↓
4. 后端调用AI审批意见生成API (/workflow/generate-approval-opinion-sync)
   ↓
5. 将AI意见展示给审批专家
   ↓
6. 审批专家进行最终审批 (/workflow/approvals/{id})
   ↓
7. 记录审计日志 (/workflow/audit-logs)
```

## 最佳实践

### 1. 错误处理
```python
try:
    response = await fetch_api()
except Exception as e:
    logger.error(f"生成审批意见失败: {e}")
    # 回退到规则引擎生成默认意见
    return default_opinion(risk_level)
```

### 2. 超时管理
```python
# 设置适当的超时时间
TIMEOUT = 30  # 秒

# 对于流式响应，可能需要更长的超时
response = requests.post(url, json=payload, timeout=TIMEOUT, stream=True)
```

### 3. 令牌限制
```python
# 控制每个请求的最大令牌数，避免过长的响应
max_tokens = 1000  # 限制在1000个令牌以内
```

### 4. 审计记录
```python
# 确保所有操作都被记录
write_audit_log(
    actor="system",
    module_name="approval_opinion",
    action="GENERATE_OPINION",
    detail=f"Generated opinion for {customer_name}"
)
```

## 故障排查

### 问题1：QWEN_API_KEY未设置
**错误信息：** `Missing QWEN_API_KEY environment variable`

**解决方案：**
1. 确保已设置环境变量
2. 检查API密钥是否正确
3. 重启应用程序使环境变量生效

### 问题2：模型返回错误
**错误信息：** `Failed to generate approval opinion`

**解决方案：**
1. 检查API密钥是否有效
2. 检查网络连接
3. 检查API配额是否用尽
4. 查看应用日志获取详细错误信息

### 问题3：响应超时
**错误信息：** `Request timeout`

**解决方案：**
1. 增加超时时间
2. 检查网络连接速度
3. 尝试使用同步方式而不是流式

## 性能优化建议

### 1. 缓存
```python
from functools import lru_cache

@lru_cache(maxsize=128)
def get_cached_opinion(risk_score, risk_level):
    # 相同风险评分和等级的意见可以缓存
    pass
```

### 2. 批量处理
```python
# 对多个客户的意见生成进行批量处理
def batch_generate_opinions(customers):
    for customer in customers:
        yield generate_approval_opinion_sync(customer)
```

### 3. 异步处理
```python
# 使用异步函数避免阻塞
@app.post("/workflow/generate-approval-opinion-async")
async def generate_approval_opinion_async(req: GenerateApprovalOpinionRequest):
    opinion = await run_in_executor(generate_opinion, req)
    return opinion
```

## 安全性考虑

1. **API密钥保护**
   - 不要在代码中硬编码API密钥
   - 使用环境变量存储敏感信息
   - 定期更新和轮换密钥

2. **输入验证**
   - 验证所有输入数据
   - 限制风险评分范围（0-100）
   - 检查金额字段的有效性

3. **日志安全**
   - 不要记录敏感的客户信息
   - 对日志进行加密存储
   - 实施日志访问控制

4. **权限控制**
   - 只有授权用户才能查看生成的意见
   - 实施基于角色的访问控制

## 未来增强

1. **多语言支持** - 支持英文、日文等其他语言的审批意见
2. **自定义提示词** - 允许用户定制生成意见的提示词
3. **意见评分** - 对生成的意见质量进行自动评分
4. **反馈机制** - 收集用户对生成意见的反馈用于模型改进
5. **批量处理** - 支持批量生成多个客户的意见

## 参考文档

- [通义千问API文档](https://help.aliyun.com/zh/dashscope/developer-reference/what-is-dashscope)
- [OpenAI Python库](https://github.com/openai/openai-python)
- [FastAPI文档](https://fastapi.tiangolo.com/)
