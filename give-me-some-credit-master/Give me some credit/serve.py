# ==================== 导入模块 ====================
# FastAPI框架和相关工具
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

# 数据处理和模型加载
import joblib  # 用于加载已训练的机器学习模型
import numpy as np  # 数值计算库

# 系统相关
import os  # 操作系统接口
import hashlib  # 密码哈希
import secrets  # 生成安全的随机数
from typing import Optional  # 类型注解
import importlib  # 动态导入模块

# 大模型API
from openai import OpenAI  # 调用OpenAI兼容的LLM API（通义千问）

# ==================== 模块初始化 ====================
mysql_connector = importlib.import_module('mysql.connector')

# ==================== FastAPI应用初始化 ====================
# 创建FastAPI应用实例
app = FastAPI(title="GiveMeSomeCredit - Predict API")

# ==================== CORS跨域配置 ====================
# 允许前端（Vue.js 5173端口）跨域请求该API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== 文件路径配置 ====================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # 当前脚本所在目录
MODEL_PATH = os.path.join(BASE_DIR, 'model_pipeline.pkl')  # 模型管道路径
RF_MODEL_PATH = os.path.join(BASE_DIR, 'rf_model.pkl')  # 随机森林模型路径
XGB_MODEL_PATH = os.path.join(BASE_DIR, 'xgb_model.pkl')  # XGBoost模型路径

# ==================== MySQL数据库配置 ====================
# 从环境变量读取数据库配置，如果不存在则使用默认值
MYSQL_HOST = os.getenv('MYSQL_HOST', '127.0.0.1')  # 数据库主机地址
MYSQL_PORT = int(os.getenv('MYSQL_PORT', '3306'))  # 数据库端口
MYSQL_USER = os.getenv('MYSQL_USER', 'root')  # 数据库用户名
MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', 'Xujiahao@7')  # 数据库密码
MYSQL_DATABASE = os.getenv('MYSQL_DATABASE', 'xjh')  # 数据库名称
MYSQL_CHARSET = os.getenv('MYSQL_CHARSET', 'utf8mb4')  # 数据库字符集

# ==================== 大模型配置 ====================
# 用于生成AI审批意见的大模型配置（通义千问）
QWEN_API_KEY = os.getenv("QWEN_API_KEY")  # 千问API密钥
QWEN_BASE_URL = os.getenv("QWEN_BASE_URL") or "https://dashscope.aliyuncs.com/compatible-mode/v1"  # API地址
QWEN_MODEL = os.getenv("QWEN_MODEL") or "deepseek-r1-0528"  # 使用的模型名称

if not os.path.exists(MODEL_PATH):
    alt = os.path.join(BASE_DIR, 'model.pkl')
    if os.path.exists(alt):
        MODEL_PATH = alt

model = None
available_models = {}
default_model_name = 'rf'
try:
    loaded = joblib.load(MODEL_PATH)
    if isinstance(loaded, dict):
        available_models = {k: v for k, v in loaded.items() if k in {'rf', 'xgb'}}
        default_model_name = loaded.get('default', 'rf')
        model = available_models.get(default_model_name) or next(iter(available_models.values()), None)
        print(f"Loaded model bundle from {MODEL_PATH}: {list(available_models.keys())}")
    else:
        model = loaded
        available_models = {'rf': loaded}
        print(f"Loaded legacy model from {MODEL_PATH}")
except Exception as e:
    print("Warning: could not load model at startup:", e)

for model_name, model_path in [('rf', RF_MODEL_PATH), ('xgb', XGB_MODEL_PATH)]:
    if model_name not in available_models and os.path.exists(model_path):
        try:
            available_models[model_name] = joblib.load(model_path)
            print(f"Loaded {model_name} model from {model_path}")
        except Exception as e:
            print(f"Warning: could not load {model_name} model from {model_path}: {e}")

if model is None and available_models:
    model = available_models.get(default_model_name) or next(iter(available_models.values()))


# ==================== 数据库连接函数 ====================
def get_connection(database: Optional[str] = MYSQL_DATABASE):
    """
    跽 MySQL 数据库连接
    
    参数:
        database: 数据库名称，默认为xjh
    
    返回:
        MySQL连接对象
    """
    config = {
        'host': MYSQL_HOST,
        'port': MYSQL_PORT,
        'user': MYSQL_USER,
        'password': MYSQL_PASSWORD,
        'charset': MYSQL_CHARSET,
        'autocommit': True,  # 自动提交
    }
    if database:
        config['database'] = database
    return mysql_connector.connect(**config)


# ==================== 密码需求处理函数 ====================
def hash_password(password: str, salt: Optional[str] = None) -> str:
    """
    使用SHA256算法带盐值哈希密码
    
    参数:
        password: 原妧
        salt: 盐值，如不指定则自动生成
    
    返回:
        格式为salt$digest的哈希值
    """
    salt = salt or secrets.token_hex(16)
    digest = hashlib.sha256(f"{salt}:{password}".encode('utf-8')).hexdigest()
    return f"{salt}${digest}"


def verify_password(password: str, password_hash: str) -> bool:
    """
    验证密码是否与哈希值匹配
    
    参数:
        password: 用户输入的密码
        password_hash: 从数据库中存储的哈希值
    
    返回:
        是否匹配
    """
    if '$' not in password_hash:
        return False
    salt, digest = password_hash.split('$', 1)
    return hash_password(password, salt) == f"{salt}${digest}"



# ==================== 数据库初始化 ====================
def init_database() -> None:
    """
    初始化数据库，创建必要的数据库和表
    
    创建的表:
        - users: 用户表
        - approvals: 审批记录表
        - audit_logs: 操作日志表
        - risk_alerts: 风险警报表
        - system_settings: 系统配置表
    """
    # 创建数据库
    server_conn = get_connection(database=None)
    try:
        server_cursor = server_conn.cursor()
        server_cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS `{MYSQL_DATABASE}` CHARACTER SET {MYSQL_CHARSET} COLLATE {MYSQL_CHARSET}_unicode_ci"
        )
        server_cursor.close()
    finally:
        server_conn.close()

    # 创建表
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        # 创建users表（用户数据：admin管理员、analyst分析师、approver审批人）
        cursor.execute(
            '''
            CREATE TABLE IF NOT EXISTS users (
                id INT NOT NULL AUTO_INCREMENT,
                username VARCHAR(64) NOT NULL,
                email VARCHAR(255) NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                role ENUM('admin', 'analyst', 'approver') NOT NULL DEFAULT 'analyst',
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (id),
                UNIQUE KEY uq_users_username (username),
                UNIQUE KEY uq_users_email (email)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            '''
        )

        # 创建默认管理员账户
        cursor.execute("SELECT COUNT(*) AS count FROM users")
        row = cursor.fetchone()
        if row and row['count'] == 0:
            cursor.execute(
                "INSERT INTO users (username, email, password_hash, role) VALUES (%s, %s, %s, %s)",
                ("admin", "admin@example.com", hash_password("123456"), "admin")
            )
        # 创建预设审批人账户（用于测试）
        cursor.execute("SELECT COUNT(*) AS count FROM users WHERE username = %s", ("xjh",))
        r = cursor.fetchone()
        if not r or r.get('count', 0) == 0:
            try:
                cursor.execute(
                    "INSERT INTO users (username, email, password_hash, role) VALUES (%s, %s, %s, %s)",
                    ("xjh", "xjh@example.com", hash_password("123456"), "approver")
                )
            except Exception:
                # 忽略重复插入错误
                pass

        # 创建approvals表（审批记录表，存储调用预残模型后的审批使可）
        cursor.execute(
            '''
            CREATE TABLE IF NOT EXISTS approvals (
                id INT NOT NULL AUTO_INCREMENT,
                prediction_id VARCHAR(64) NOT NULL,
                customer_id VARCHAR(64) NOT NULL,
                customer_name VARCHAR(255) NOT NULL,
                loan_amount DECIMAL(18,2) NOT NULL,
                risk_score INT NOT NULL,
                risk_level ENUM('low', 'medium', 'high') NOT NULL,
                status ENUM('pending', 'approved', 'rejected', 'manual_review') NOT NULL DEFAULT 'pending',
                recommendation VARCHAR(255) NOT NULL,
                reviewer VARCHAR(64) DEFAULT NULL,
                review_comment VARCHAR(500) DEFAULT NULL,
                created_by VARCHAR(64) DEFAULT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                reviewed_at TIMESTAMP NULL DEFAULT NULL,
                PRIMARY KEY (id),
                UNIQUE KEY uq_approvals_prediction (prediction_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            '''
        )

        # 创建audit_logs表（操作日志表，记录应用的所有群体操作）
        cursor.execute(
            '''
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INT NOT NULL AUTO_INCREMENT,
                actor VARCHAR(64) NOT NULL,
                module_name VARCHAR(64) NOT NULL,
                action VARCHAR(128) NOT NULL,
                detail TEXT,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            '''
        )

        # 创建risk_alerts表（风险警报表、突出高风险客户）
        cursor.execute(
            '''
            CREATE TABLE IF NOT EXISTS risk_alerts (
                id INT NOT NULL AUTO_INCREMENT,
                approval_id INT DEFAULT NULL,
                customer_name VARCHAR(255) NOT NULL,
                risk_score INT NOT NULL,
                risk_level ENUM('low', 'medium', 'high') NOT NULL,
                alert_type VARCHAR(64) NOT NULL,
                status ENUM('open', 'resolved') NOT NULL DEFAULT 'open',
                message VARCHAR(500) NOT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                resolved_at TIMESTAMP NULL DEFAULT NULL,
                PRIMARY KEY (id),
                KEY idx_alert_status (status)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            '''
        )

        cursor.execute(
            '''
            CREATE TABLE IF NOT EXISTS system_settings (
                id INT NOT NULL AUTO_INCREMENT,
                setting_key VARCHAR(64) NOT NULL,
                setting_value VARCHAR(255) NOT NULL,
                updated_by VARCHAR(64) DEFAULT NULL,
                updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                PRIMARY KEY (id),
                UNIQUE KEY uq_setting_key (setting_key)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            '''
        )
        cursor.close()
    finally:
        conn.close()


# ==================== 用户管理函数 ====================
def get_user_by_username(username: str):
    """
    根据用户名查询用户
    
    参数:
        username: 用户名
    
    返回:
        用户记录，包含id、username、email、password_hash、role
    """
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, username, email, password_hash, role FROM users WHERE username = %s",
            (username,)
        )
        row = cursor.fetchone()
        cursor.close()
        return row
    finally:
        conn.close()


def get_user_by_email(email: str):
    """
    根据邮箱查询用户
    
    参数:
        email: 邮箱
    
    返回:
        用户记录，包含id、username、email、password_hash、role
    """
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, username, email, password_hash, role FROM users WHERE email = %s",
            (email,)
        )
        row = cursor.fetchone()
        cursor.close()
        return row
    finally:
        conn.close()


def create_user(username: str, email: str, password: str, role: str = 'analyst'):
    """
    创建新用户
    
    参数:
        username: 用户名
        email: 邮箱
        password: 密码（明文，会被哈希）
        role: 用户角色（admin、analyst、approver），默认analyst
    
    返回:
        新用户ID
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, email, password_hash, role) VALUES (%s, %s, %s, %s)",
            (username, email, hash_password(password), role)
        )
        conn.commit()
        user_id = cursor.lastrowid
        cursor.close()
        return user_id
    finally:
        conn.close()


# ==================== 数据转换函数 ====================
def row_to_user(row):
    """
    把数据库记录转换为前端可使用的用户对象，隐藏密码哈希值
    """
    return {
        "id": f"user_{row['id']}",
        "username": row["username"],
        "email": row["email"],
        "role": row["role"]
    }


# ==================== 初始化数据库 ====================
init_database()


# ==================== 请求数据模型 (Pydantic) ====================
# 这些类定义了API端点的请求体格式，Pydantic会自动验证和转换数据类型

class LoginRequest(BaseModel):
    """
    登录请求数据模型
    """
    username: str  # 用户名
    password: str  # 密码


class RegisterRequest(BaseModel):
    """
    注册请求数据模型
    """
    username: str  # 新用户名
    email: str  # 新邮箱
    password: str  # 新密码


class PredictRequest(BaseModel):
    """
    风险预测请求数据模型
    包含客户的各种财务指标，用于模型预测违约风险
    """
    modelName: str = 'rf'  # 使用的模型名称（rf=随机森林, xgb=XGBoost）
    # 以下字段是来自"Give Me Some Credit"数据集的特征
    RevolvingUtilizationOfUnsecuredLines: float  # 无担保信用额度使用率
    age: int  # 年龄
    NumberOfTime30_59DaysPastDueNotWorse: float = 0  # 30-59天逾期次数
    DebtRatio: float  # 债务比率
    MonthlyIncome: float = 0  # 月收入
    NumberOfOpenCreditLinesAndLoans: float = 0  # 开放信用额度数
    NumberOfTimes90DaysLate: float = 0  # 90天以上逾期次数
    NumberRealEstateLoansOrLines: float = 0  # 不动产贷款数
    NumberOfTime60_89DaysPastDueNotWorse: float = 0  # 60-89天逾期次数
    NumberOfDependents: float = 0  # 受抚养人数


class ApprovalCreateRequest(BaseModel):
    """
    创建审批记录请求数据模型
    当风险预测完成后，创建一条审批记录供审批人审核
    """
    predictionId: str  # 预测ID
    customerId: str  # 客户ID
    customerName: str  # 客户名称
    loanAmount: float  # 贷款金额
    riskScore: int  # 风险评分（0-100）
    riskLevel: str  # 风险等级（low/medium/high）
    createdBy: str = 'system'  # 记录创建者


class ApprovalReviewRequest(BaseModel):
    """
    审批审核请求数据模型
    审批人用来对审批记录进行最终审核和决策
    """
    status: str  # 最终状态（approved/rejected/manual_review）
    reviewer: str  # 审批人用户名
    reviewComment: str = ''  # 审批意见


class GenerateApprovalOpinionRequest(BaseModel):
    """
    生成审批意见的请求数据模型
    使用大模型（通义千问）生成AI审批意见
    """
    customerId: str
    customerName: str
    loanAmount: float
    riskScore: int
    riskLevel: str
    customerProfile: dict  # 客户画像信息，包含各种特征
    riskControlStrategy: str = "高风险客户需提供担保"  # 银行的风控策略
    model: str = "deepseek-r1-0528"  # 指定使用的模型


class AuditLogCreateRequest(BaseModel):
    """
    创建审计日志请求数据模型
    """
    actor: str  # 操作执行者（用户名）
    moduleName: str  # 模块名称
    action: str  # 操作动作
    detail: str = ''  # 操作详情


# ==================== 自定义异常处理 ====================
from fastapi.exceptions import RequestValidationError
from starlette.responses import JSONResponse

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    """
    捕获请求数据验证错误
    返回详细的验证错误信息，便于调试
    """
    return JSONResponse(
        status_code=422,
        content={
            "detail": exc.errors(),
            "body": await request.body() if request.method in ["POST", "PUT"] else None
        },
    )


# ==================== 系统健康检查 ====================
@app.get("/health")
def health():
    """
    健康检查端点
    返回系统各项状态：模型加载、数据库连接等
    """
    return {
        "status": "ok",
        "model_loaded": model is not None,
        "available_models": list(available_models.keys()),
        "default_model": default_model_name,
        "database": MYSQL_DATABASE,
        "mysql_host": MYSQL_HOST,
        "mysql_port": MYSQL_PORT
    }

# ==================== 模型管理 ====================
@app.get("/models")
def list_models():
    """
    获取可用的风险预测模型列表
    
    返回:
        - default: 默认使用的模型名称
        - items: 可用模型列表
    """
    return {
        "default": default_model_name,
        "items": [
            {"value": "rf", "label": "随机森林"},
            {"value": "xgb", "label": "XGBoost"}
        ]
    }


# ==================== 认证管理 ====================
@app.post("/auth/register")
def register(req: RegisterRequest):
    """
    用户注册端点
    
    验证:
        - 用户名和邮箱不能重复
        - 密码长度至少6个字符
    
    返回:
        - message: "registered"
        - user: 新建用户信息（不包含密码哈希）
        - userId: 用户ID
    """
    username = req.username.strip()
    email = req.email.strip().lower()
    password = req.password

    # 验证输入数据
    if not username or not email or len(password) < 6:
        raise HTTPException(status_code=400, detail="invalid registration data")

    # 检查用户名和邮箱是否已存在
    if get_user_by_username(username):
        raise HTTPException(status_code=409, detail="username already exists")
    if get_user_by_email(email):
        raise HTTPException(status_code=409, detail="email already exists")

    # 创建用户
    user_id = create_user(username, email, password)
    row = get_user_by_username(username)
    if row is None:
        raise HTTPException(status_code=500, detail="failed to create user")

    # 记录审计日志
    write_audit_log(username, 'auth', 'REGISTER', f'{username} registered new account')

    return {"message": "registered", "user": row_to_user(row), "userId": user_id}


@app.post("/auth/login")
def login(req: LoginRequest):
    """
    用户登录端点
    
    验证用户名和密码，返回用户信息
    
    返回:
        - message: "logged_in"
        - user: 用户信息（不包含密码哈希）
    """
    username = req.username.strip()
    password = req.password

    # 验证输入
    if not username or not password:
        raise HTTPException(status_code=400, detail="invalid login data")

    # 查询用户并验证密码
    row = get_user_by_username(username)
    if row is None or not verify_password(password, row["password_hash"]):
        raise HTTPException(status_code=401, detail="invalid username or password")

    # 记录审计日志
    write_audit_log(username, 'auth', 'LOGIN', f'{username} logged in successfully')

    return {"message": "logged_in", "user": row_to_user(row)}


@app.get("/")
def root():
    """
    根端点，返回API基本状态信息
    """
    return {"status": "ok", "model_loaded": model is not None, "database_loaded": True, "database": MYSQL_DATABASE}


# ==================== 审计和日志函数 ====================
def write_audit_log(actor: str, module_name: str, action: str, detail: str = '') -> None:
    """
    记录审计日志
    用于追踪系统中所有重要操作
    
    参数:
        actor: 操作执行者（用户名）
        module_name: 模块名称（如'auth'、'approval'等）
        action: 操作动作（如'LOGIN'、'REGISTER'等）
        detail: 操作详情描述
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO audit_logs (actor, module_name, action, detail) VALUES (%s, %s, %s, %s)",
            (actor, module_name, action, detail)
        )
        conn.commit()
        cursor.close()
    finally:
        conn.close()


def create_risk_alert(approval_id: int, customer_name: str, risk_score: int, risk_level: str, message: str) -> None:
    """
    创建风险警报
    当客户风险等级较高时，自动创建警报以供管理员关注
    
    参数:
        approval_id: 审批记录ID
        customer_name: 客户名称
        risk_score: 风险评分（0-100）
        risk_level: 风险等级（low/medium/high）
        message: 警报消息
    """
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO risk_alerts (approval_id, customer_name, risk_score, risk_level, alert_type, message)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (approval_id, customer_name, risk_score, risk_level, 'risk_warning', message)
        )
        conn.commit()
        cursor.close()
    finally:
        conn.close()


def row_to_approval(row):
    """
    把数据库审批记录转换为前端可使用的格式
    """
    recommendation_map = {
        'low': '自动通过',
        'medium': '人工复核',
        'high': '拒绝或重点审核'
    }
    return {
        'id': row['id'],
        'predictionId': row['prediction_id'],
        'customerId': row['customer_id'],
        'customerName': row['customer_name'],
        'loanAmount': float(row['loan_amount']),
        'riskScore': row['risk_score'],
        'riskLevel': row['risk_level'],
        'status': row['status'],
        'recommendation': row.get('recommendation', recommendation_map.get(row['risk_level'], '人工复核')),
        'reviewer': row.get('reviewer'),
        'reviewComment': row.get('review_comment') or '',
        'createdBy': row.get('created_by') or 'system',
        'createdAt': row.get('created_at').isoformat() if row.get('created_at') else None,
        'reviewedAt': row.get('reviewed_at').isoformat() if row.get('reviewed_at') else None
    }


def row_to_audit_log(row):
    """
    把数据库审计日志记录转换为前端可使用的格式
    """
    return {
        'id': row['id'],
        'actor': row['actor'],
        'moduleName': row['module_name'],
        'action': row['action'],
        'detail': row.get('detail') or '',
        'createdAt': row.get('created_at').isoformat() if row.get('created_at') else None
    }


def row_to_risk_alert(row):
    """
    把数据库风险警报记录转换为前端可使用的格式
    """
    return {
        'id': row['id'],
        'approvalId': row.get('approval_id'),
        'customerName': row['customer_name'],
        'riskScore': row['risk_score'],
        'riskLevel': row['risk_level'],
        'alertType': row['alert_type'],
        'status': row['status'],
        'message': row['message'],
        'createdAt': row.get('created_at').isoformat() if row.get('created_at') else None,
        'resolvedAt': row.get('resolved_at').isoformat() if row.get('resolved_at') else None
    }


@app.post("/predict")
def predict(req: PredictRequest):
    """
    风险预测API端点
    使用机器学习模型预测客户违约风险
    
    返回:
        - riskProb: 违约概率（0-1）
        - riskScore: 风险评分（0-100）
        - riskLevel: 风险等级（low/medium/high）
        - modelName: 使用的模型名称
    """
    # 选择使用的模型
    selected_model = available_models.get(req.modelName) or available_models.get(default_model_name) or model
    if selected_model is None:
        return {"error": "model not loaded"}

    # 组织特征数据为numpy数组
    X = np.array([[
        req.RevolvingUtilizationOfUnsecuredLines,
        req.age,
        req.NumberOfTime30_59DaysPastDueNotWorse,
        req.DebtRatio,
        req.MonthlyIncome,
        req.NumberOfOpenCreditLinesAndLoans,
        req.NumberOfTimes90DaysLate,
        req.NumberRealEstateLoansOrLines,
        req.NumberOfTime60_89DaysPastDueNotWorse,
        req.NumberOfDependents
    ]])

    # 预测违约概率
    prob = float(selected_model.predict_proba(X)[0][1])
    # 转换为0-100的评分
    score = int(round(prob * 100))
    # 根据评分划分风险等级
    level = 'low' if score <= 35 else 'medium' if score <= 70 else 'high'

    return {"riskProb": prob, "riskScore": score, "riskLevel": level, "modelName": req.modelName if req.modelName in available_models else default_model_name}


# ==================== 审批工作流 ====================
@app.post("/workflow/approvals")
def create_approval(req: ApprovalCreateRequest):
    """
    创建审批记录
    
    在风险预测后，创建一条审批记录，等待审批人员进行审核决策
    如果风险等级为高，自动创建风险警报
    
    参数:
        req: 包含预测结果的请求数据
    
    返回:
        - message: "approval_created"
        - approval: 新建审批记录信息
    """
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        # 根据风险等级自动生成建议
        recommendation = '自动通过' if req.riskLevel == 'low' else '人工复核' if req.riskLevel == 'medium' else '拒绝或重点审核'
        # 创建审批记录
        cursor.execute(
            """
            INSERT INTO approvals (
                prediction_id, customer_id, customer_name, loan_amount,
                risk_score, risk_level, status, recommendation, created_by
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (req.predictionId, req.customerId, req.customerName, req.loanAmount, req.riskScore, req.riskLevel, 'pending', recommendation, req.createdBy)
        )
        approval_id = cursor.lastrowid
        conn.commit()
        # 查询新建的审批记录
        cursor.execute("SELECT * FROM approvals WHERE id = %s", (approval_id,))
        approval_row = cursor.fetchone()
        cursor.close()

        # 记录审计日志
        write_audit_log(req.createdBy, 'approval', 'CREATE_APPROVAL', f'{req.customerName} created with status pending')
        # 如果风险等级高，创建风险警报
        if req.riskLevel == 'high' or req.riskScore >= 70:
            create_risk_alert(approval_id, req.customerName, req.riskScore, req.riskLevel, f'客户 {req.customerName} 风险等级较高，需要重点关注')

        return {'message': 'approval_created', 'approval': row_to_approval(approval_row)}
    finally:
        conn.close()


@app.get("/workflow/approvals")
def list_approvals(status: Optional[str] = None):
    """
    获取审批记录列表
    
    参数:
        status: 可选的状态过滤（pending/approved/rejected/manual_review）
    
    返回:
        - items: 审批记录列表，按创建时间倒序排列
    """
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        if status:
            cursor.execute("SELECT * FROM approvals WHERE status = %s ORDER BY created_at DESC", (status,))
        else:
            cursor.execute("SELECT * FROM approvals ORDER BY created_at DESC")
        rows = cursor.fetchall()
        cursor.close()
        return {'items': [row_to_approval(row) for row in rows]}
    finally:
        conn.close()


@app.patch("/workflow/approvals/{approval_id}")
def review_approval(approval_id: int, req: ApprovalReviewRequest):
    """
    审批人员审核审批记录
    
    权限验证:
        只有approver或admin角色的用户才能进行审批
    
    参数:
        approval_id: 审批记录ID
        req: 包含审批决策和意见的请求数据
    
    返回:
        - message: "approval_updated"
        - approval: 更新后的审批记录信息
    """
    # 验证状态值
    if req.status not in {'approved', 'rejected', 'manual_review'}:
        raise HTTPException(status_code=400, detail='invalid status')

    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        # 查询现有审批记录
        cursor.execute(
            "SELECT * FROM approvals WHERE id = %s",
            (approval_id,)
        )
        existing = cursor.fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail='approval not found')

        # 验证审批人权限（需为approver或admin）
        reviewer_row = get_user_by_username(req.reviewer)
        if not reviewer_row or reviewer_row.get('role') not in {'approver', 'admin'}:
            raise HTTPException(status_code=403, detail='permission denied: reviewer must be approver or admin')

        # 更新审批记录
        cursor.execute(
            """
            UPDATE approvals
            SET status = %s, reviewer = %s, review_comment = %s, reviewed_at = NOW()
            WHERE id = %s
            """,
            (req.status, req.reviewer, req.reviewComment, approval_id)
        )
        conn.commit()

        cursor.execute("SELECT * FROM approvals WHERE id = %s", (approval_id,))
        updated = cursor.fetchone()
        cursor.close()

        write_audit_log(req.reviewer, 'approval', 'REVIEW_APPROVAL', f'{existing["customer_name"]} => {req.status}')

        if req.status in {'approved', 'rejected'}:
            conn2 = get_connection()
            try:
                cursor2 = conn2.cursor()
                cursor2.execute(
                    "UPDATE risk_alerts SET status = 'resolved', resolved_at = NOW() WHERE approval_id = %s AND status = 'open'",
                    (approval_id,)
                )
                conn2.commit()
                cursor2.close()
            finally:
                conn2.close()

        return {'message': 'approval_updated', 'approval': row_to_approval(updated)}
    finally:
        conn.close()


# ==================== 审计日志和风险警报 ====================
@app.get("/workflow/audit-logs")
def list_audit_logs(limit: int = 100):
    """
    获取审计日志列表
    
    参数:
        limit: 最大返回数量，默认100
    
    返回:
        - items: 审计日志列表，按创建时间倒序排列
    """
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM audit_logs ORDER BY created_at DESC LIMIT %s", (limit,))
        rows = cursor.fetchall()
        cursor.close()
        return {'items': [row_to_audit_log(row) for row in rows]}
    finally:
        conn.close()


@app.get("/workflow/risk-alerts")
def list_risk_alerts(status: Optional[str] = None):
    """
    获取风险警报列表
    
    参数:
        status: 可选的状态过滤（open/resolved）
    
    返回:
        - items: 风险警报列表，按创建时间倒序排列
    """
    conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        if status:
            cursor.execute("SELECT * FROM risk_alerts WHERE status = %s ORDER BY created_at DESC", (status,))
        else:
            cursor.execute("SELECT * FROM risk_alerts ORDER BY created_at DESC")
        rows = cursor.fetchall()
        cursor.close()
        return {'items': [row_to_risk_alert(row) for row in rows]}
    finally:
        conn.close()


@app.post("/workflow/audit-logs")
def create_audit_log(req: AuditLogCreateRequest):
    """
    创建审计日志
    
    参数:
        req: 包含操作信息的请求数据
    
    返回:
        - message: "audit_logged"
    """
    write_audit_log(req.actor, req.moduleName, req.action, req.detail)
    return {'message': 'audit_logged'}


# ==================== AI审批意见生成 ====================
@app.post("/workflow/generate-approval-opinion")
def generate_approval_opinion(req: GenerateApprovalOpinionRequest):
    """
    生成审批意见的API端点（流式响应）
    
    使用大模型（通义千问/DeepSeek）基于客户信息和风险数据生成AI审批意见
    响应以流式方式返回，适合长文本生成
    
    参数:
        req: 包含客户信息和风险数据的请求数据
    
    返回:
        流式文本：AI生成的审批意见
    """
    if not QWEN_API_KEY:
        return {"error": "Missing QWEN_API_KEY environment variable"}

    def generate():
        """
        内部生成器函数，产生流式的审批意见文本
        """
        try:
            # 构建提示词（System Prompt）
            prompt = f"""
请根据以下信息，模拟信贷审批专家，给出初步的审批意见。

**客户信息：**
- 客户名称：{req.customerName}
- 客户ID：{req.customerId}
- 贷款金额：{req.loanAmount}元

**风险评估：**
- 风险评分：{req.riskScore}分（0-100，分数越高风险越大）
- 风险等级：{req.riskLevel}

**客户画像：**
{_format_customer_profile(req.customerProfile)}

**银行风控策略：**
{req.riskControlStrategy}

**要求：**
1. 用中文给出明确的审批结论，如"建议批准"、"建议有条件批准"、"建议拒贷"
2. 提供详细的理由说明
3. 如果有条件，请明确条件要求（如担保、利率调整等）
4. 考虑风险评分和客户历史记录
"""

            # 初始化OpenAI兼容客户端（使用通义千问/DeepSeek）
            client = OpenAI(api_key=QWEN_API_KEY, base_url=QWEN_BASE_URL)
            # 调用大模型生成审批意见
            response = client.chat.completions.create(
                model=req.model or QWEN_MODEL,  # 使用指定的模型或默认模型
                messages=[
                    {"role": "system", "content": "你是一名经验丰富的信贷审批专家。请根据提供的客户信息和风险数据，给出专业的审批意见。"},
                    {"role": "user", "content": prompt}
                ],
                stream=True,  # 启用流式响应
                temperature=0.7,  # 控制生成的多样性
                max_tokens=10000,  # 限制输出长度
            )
            
            # 流式处理响应，逐段返回
            full_response = ""
            for chunk in response:
                if not chunk.choices:
                    continue
                delta = chunk.choices[0].delta
                content = getattr(delta, "content", None)
                if content:
                    full_response += content
                    yield content  # 流式返回内容
            
            # 记录审计日志
            write_audit_log("system", "approval_opinion", "GENERATE_OPINION", 
                          f"Generated approval opinion for customer {req.customerName}")
            
        except Exception as e:
            # 错误处理
            yield f"\n[ERROR] Failed to generate approval opinion: {str(e)}"

    # 返回流式响应对象
    return StreamingResponse(generate(), media_type='text/plain; charset=utf-8')


@app.post("/workflow/generate-approval-opinion-sync")
def generate_approval_opinion_sync(req: GenerateApprovalOpinionRequest):
    """
    同步版本：生成审批意见并返回完整文本（非流式）
    """
    if not QWEN_API_KEY:
        return {"error": "Missing QWEN_API_KEY environment variable"}

    try:
        # 构建提示词
        prompt = f"""
请根据以下信息，模拟信贷审批专家，给出初步的审批意见。

**客户信息：**
- 客户名称：{req.customerName}
- 客户ID：{req.customerId}
- 贷款金额：{req.loanAmount}元

**风险评估：**
- 风险评分：{req.riskScore}分（0-100，分数越高风险越大）
- 风险等级：{req.riskLevel}

**客户画像：**
{_format_customer_profile(req.customerProfile)}

**银行风控策略：**
{req.riskControlStrategy}

**要求：**
1. 用中文给出明确的审批结论，如"建议批准"、"建议有条件批准"、"建议拒贷"
2. 提供详细的理由说明
3. 如果有条件，请明确条件要求（如担保、利率调整等）
4. 考虑风险评分和客户历史记录
"""

        # 调用通义千问模型
        client = OpenAI(api_key=QWEN_API_KEY, base_url=QWEN_BASE_URL)
        response = client.chat.completions.create(
            model=req.model or QWEN_MODEL,
            messages=[
                {"role": "system", "content": "你是一名经验丰富的信贷审批专家。请根据提供的客户信息和风险数据，给出专业的审批意见。"},
                {"role": "user", "content": prompt}
            ],
            stream=False,  # 非流式响应
            temperature=0.7,
            max_tokens=10000,
        )
        
        # 提取生成的文本内容
        opinion_text = response.choices[0].message.content
        
        # 记录审批意见生成事件
        write_audit_log("system", "approval_opinion", "GENERATE_OPINION", 
                      f"Generated approval opinion for customer {req.customerName}")
        
        # 返回完整的JSON响应
        return {
            "message": "approval_opinion_generated",
            "customerId": req.customerId,
            "customerName": req.customerName,
            "riskScore": req.riskScore,
            "riskLevel": req.riskLevel,
            "opinion": opinion_text,  # AI生成的完整审批意见
            "model": req.model or QWEN_MODEL
        }
        
    except Exception as e:
        # 返回错误信息
        return {"error": f"Failed to generate approval opinion: {str(e)}"}


# ==================== 辅助函数 ====================
def _format_customer_profile(profile: dict) -> str:
    """
    格式化客户画像信息为可读的字符串
    
    用于在生成AI审批意见时，将客户特征信息格式化为提示词的一部分
    
    参数:
        profile: 客户画像字典，包含各种特征（如年龄、收入、贷款历史等）
    
    返回:
        格式化后的字符串，包含所有特征信息，或"无客户画像信息"
    """
    if not profile:
        return "无客户画像信息"
    
    lines = []
    for key, value in profile.items():
        # 将下划线转换为空格并首字母大写，使键名更可读
        key_display = key.replace("_", " ").title()
        lines.append(f"- {key_display}: {value}")
    
    # 返回格式化的客户画像信息
    return "\n".join(lines) if lines else "无客户画像信息"


# ==================== 新闻中心功能 ====================
# 新闻爬虫模块，用于获取财联社实时新闻

import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time

class NewsCache:
    """
    新闻缓存类，减少对财联社服务器的请求
    缓存新闻数据，每30分钟更新一次
    """
    def __init__(self):
        self.cache = None
        self.last_update = None
        self.cache_duration = 1800  # 缓存30分钟
    
    def is_valid(self) -> bool:
        """检查缓存是否有效"""
        if self.cache is None or self.last_update is None:
            return False
        return (time.time() - self.last_update) < self.cache_duration
    
    def set(self, data):
        """设置缓存数据"""
        self.cache = data
        self.last_update = time.time()
    
    def get(self):
        """获取缓存数据"""
        if self.is_valid():
            return self.cache
        return None


# 全局新闻缓存实例
news_cache = NewsCache()


def fetch_cls_news(limit: int = 20) -> list:
    """
    从财联社获取最新新闻
    
    参数:
        limit: 获取新闻的数量，默认20条
    
    返回:
        新闻列表，每条新闻包含：
        - id: 新闻ID
        - title: 新闻标题
        - content: 新闻内容/摘要
        - timestamp: 发布时间
        - source: 新闻来源
        - url: 新闻链接
    """
    try:
        # 首先检查缓存
        cached_news = news_cache.get()
        if cached_news:
            return cached_news[:limit]
        
        # 财联社电报板块URL
        url = "https://www.cls.cn/telegraph"
        
        # 请求头，模拟浏览器
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        # 发送请求
        response = requests.get(url, headers=headers, timeout=10)
        response.encoding = 'utf-8'
        
        # 解析HTML
        soup = BeautifulSoup(response.text, 'html.parser')

        news_list = []

        # 财联社电报页面的真实结构是卡片式内容块，正文位于 telegraph-content-box 中
        news_cards = soup.select('div.p-t-20.p-b-20.b-b-w-1.b-b-s-s.b-c-e6e7ea')

        for idx, card in enumerate(news_cards[:limit]):
            try:
                # 提取正文文本，格式通常为“13:03:50 财联社5月1日电，...”
                content_elem = card.select_one('div.telegraph-content-box')
                if not content_elem:
                    continue

                raw_text = content_elem.get_text(' ', strip=True)
                if not raw_text:
                    continue

                timestamp = datetime.now().strftime('%H:%M')
                content = raw_text

                # 如果正文前面包含时间戳，则拆出来
                import re
                match = re.match(r'^(\d{2}:\d{2}:\d{2})\s+(.*)$', raw_text)
                if match:
                    timestamp = match.group(1)
                    content = match.group(2).strip()

                # 标题直接取正文前半段，保证列表卡片可读
                title = content[:48].rstrip('，。；： ') if len(content) > 48 else content

                # 优先使用条目内可点击链接；如果没有，则回退到电报页面本身
                link = '#'
                link_elem = card.select_one('a[href^="/detail/"]')
                if link_elem and link_elem.get('href'):
                    link = link_elem.get('href')
                elif card.select_one('a[href^="/telegraph/"]'):
                    link = card.select_one('a[href^="/telegraph/"]').get('href') or '#'

                if link.startswith('/'):
                    link = 'https://www.cls.cn' + link
                elif not link.startswith('http'):
                    link = 'https://www.cls.cn/telegraph'

                news_item = {
                    'id': f'news_{idx}_{int(time.time())}',
                    'title': title,
                    'content': content,
                    'timestamp': timestamp,
                    'source': '财联社',
                    'url': link
                }
                
                news_list.append(news_item)
            except Exception as e:
                # 记录错误但继续处理
                print(f"Error parsing news item: {e}")
                continue
        
        # 如果没有获取到新闻，返回示例新闻
        if not news_list:
            news_list = _get_fallback_news()
        
        # 缓存新闻数据
        news_cache.set(news_list)
        
        return news_list[:limit]
    
    except Exception as e:
        print(f"Error fetching news from CLS: {e}")
        # 返回备用新闻
        return _get_fallback_news()


def _get_fallback_news() -> list:
    """
    返回备用新闻（当无法连接到财联社时）
    用于演示和测试
    """
    return [
        {
            'id': 'fallback_1',
            'title': '财联社新闻服务暂时不可用',
            'content': '正在尝试连接财联社电报，请稍后刷新页面...',
            'timestamp': datetime.now().strftime('%H:%M'),
            'source': '系统',
            'url': 'https://www.cls.cn'
        }
    ]


@app.get("/news/list")
def get_news_list(limit: int = 20):
    """
    获取最新新闻列表端点
    
    从财联社的电报板块获取最新新闻，支持缓存以减少服务器负载
    
    参数:
        limit: 获取新闻条数，默认20条，最多100条
    
    返回:
        - items: 新闻列表
        - count: 返回的新闻数量
        - timestamp: 更新时间戳
        - source: 新闻来源
    """
    # 限制最多获取100条
    limit = min(limit, 100)
    
    try:
        news_list = fetch_cls_news(limit=limit)
        
        # 记录审计日志
        write_audit_log('system', 'news', 'FETCH_NEWS', f'Fetched {len(news_list)} news items')
        
        return {
            'message': 'success',
            'items': news_list,
            'count': len(news_list),
            'timestamp': datetime.now().isoformat(),
            'source': '财联社电报'
        }
    except Exception as e:
        return {
            'message': 'error',
            'error': str(e),
            'items': _get_fallback_news(),
            'count': 1,
            'source': '系统备用'
        }


@app.get("/news/search")
def search_news(keyword: str, limit: int = 20):
    """
    搜索新闻端点
    
    根据关键词搜索相关新闻
    
    参数:
        keyword: 搜索关键词
        limit: 返回结果数量限制
    
    返回:
        - items: 搜索结果列表
        - keyword: 搜索关键词
        - count: 结果数量
    """
    try:
        all_news = fetch_cls_news(limit=50)  # 先获取50条新闻
        
        # 进行本地搜索
        search_results = []
        keyword_lower = keyword.lower()
        
        for news in all_news:
            if (keyword_lower in news['title'].lower() or 
                keyword_lower in news['content'].lower()):
                search_results.append(news)
            
            if len(search_results) >= limit:
                break
        
        # 记录搜索操作
        write_audit_log('system', 'news', 'SEARCH_NEWS', f'Search keyword: {keyword}, found {len(search_results)} results')
        
        return {
            'message': 'success',
            'items': search_results,
            'keyword': keyword,
            'count': len(search_results)
        }
    except Exception as e:
        return {
            'message': 'error',
            'error': str(e),
            'items': [],
            'keyword': keyword,
            'count': 0
        }


@app.post("/news/refresh")
def refresh_news():
    """
    刷新新闻缓存端点
    
    立即更新新闻缓存，不等待缓存过期
    
    返回:
        - message: 操作结果
        - newsCount: 获取的新闻数量
    """
    try:
        # 清除缓存，强制重新获取
        news_cache.cache = None
        news_cache.last_update = None
        
        # 获取新的新闻
        news_list = fetch_cls_news(limit=20)
        
        # 记录审计日志
        write_audit_log('system', 'news', 'REFRESH_NEWS', f'News cache refreshed, {len(news_list)} items')
        
        return {
            'message': 'news_refreshed',
            'newsCount': len(news_list)
        }
    except Exception as e:
        return {
            'message': 'error',
            'error': str(e)
        }

