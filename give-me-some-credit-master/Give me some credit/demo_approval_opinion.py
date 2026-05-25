#!/usr/bin/env python3
"""
演示脚本：展示如何使用生成审批意见的API

使用方法：
1. 确保FastAPI服务器已启动（python serve.py）
2. 设置环境变量：
   - QWEN_API_KEY: 您的通义千问API密钥
   - QWEN_BASE_URL: API基础URL（可选，默认为https://dashscope.aliyuncs.com/compatible-mode/v1）
   - QWEN_MODEL: 模型名称（可选，默认为deepseek-r1-0528）
3. 运行此脚本：python demo_approval_opinion.py
"""

import requests
import json
import os
from typing import Dict, Any

# API服务地址
API_BASE_URL = "http://localhost:8000"

# 同步方式生成审批意见（推荐用于前端调用）
def generate_approval_opinion_sync(
    customer_id: str,
    customer_name: str,
    loan_amount: float,
    risk_score: int,
    risk_level: str,
    customer_profile: Dict[str, Any],
    risk_control_strategy: str = "高风险客户需提供担保"
) -> Dict[str, Any]:
    """
    同步调用API生成审批意见
    
    Args:
        customer_id: 客户ID
        customer_name: 客户名称
        loan_amount: 贷款金额
        risk_score: 风险评分（0-100）
        risk_level: 风险等级（low/medium/high）
        customer_profile: 客户画像信息
        risk_control_strategy: 银行风控策略
    
    Returns:
        API响应结果
    """
    url = f"{API_BASE_URL}/workflow/generate-approval-opinion-sync"
    
    payload = {
        "customerId": customer_id,
        "customerName": customer_name,
        "loanAmount": loan_amount,
        "riskScore": risk_score,
        "riskLevel": risk_level,
        "customerProfile": customer_profile,
        "riskControlStrategy": risk_control_strategy
    }
    
    print(f"\n请求URL: {url}")
    print(f"请求数据: {json.dumps(payload, ensure_ascii=False, indent=2)}")
    print("\n" + "="*60)
    print("生成审批意见中...")
    print("="*60 + "\n")
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        result = response.json()
        
        if "error" in result:
            print(f"错误: {result['error']}")
            return result
        
        print(f"客户名称: {result.get('customerName')}")
        print(f"风险评分: {result.get('riskScore')}")
        print(f"风险等级: {result.get('riskLevel')}")
        print("\n---审批意见---\n")
        print(result.get('opinion', ''))
        print("\n" + "="*60)
        
        return result
    except requests.exceptions.RequestException as e:
        print(f"请求失败: {e}")
        return {"error": str(e)}


# 流式方式生成审批意见（用于实时显示生成过程）
def generate_approval_opinion_stream(
    customer_id: str,
    customer_name: str,
    loan_amount: float,
    risk_score: int,
    risk_level: str,
    customer_profile: Dict[str, Any],
    risk_control_strategy: str = "高风险客户需提供担保"
) -> str:
    """
    流式调用API生成审批意见
    
    Args:
        customer_id: 客户ID
        customer_name: 客户名称
        loan_amount: 贷款金额
        risk_score: 风险评分（0-100）
        risk_level: 风险等级（low/medium/high）
        customer_profile: 客户画像信息
        risk_control_strategy: 银行风控策略
    
    Returns:
        完整的审批意见文本
    """
    url = f"{API_BASE_URL}/workflow/generate-approval-opinion"
    
    payload = {
        "customerId": customer_id,
        "customerName": customer_name,
        "loanAmount": loan_amount,
        "riskScore": risk_score,
        "riskLevel": risk_level,
        "customerProfile": customer_profile,
        "riskControlStrategy": risk_control_strategy
    }
    
    print(f"\n请求URL: {url}")
    print(f"请求数据: {json.dumps(payload, ensure_ascii=False, indent=2)}")
    print("\n" + "="*60)
    print("生成审批意见中（流式）...")
    print("="*60 + "\n")
    
    full_text = ""
    try:
        response = requests.post(url, json=payload, stream=True)
        response.raise_for_status()
        
        for chunk in response.iter_content(decode_unicode=True):
            if chunk:
                print(chunk, end="", flush=True)
                full_text += chunk
        
        print("\n\n" + "="*60)
        return full_text
    except requests.exceptions.RequestException as e:
        print(f"\n请求失败: {e}")
        return ""


def main():
    """主函数：演示API调用"""
    
    print("="*60)
    print("信贷审批AI意见生成系统 - 演示脚本")
    print("="*60)
    
    # 检查API密钥
    api_key = os.getenv("QWEN_API_KEY")
    if not api_key:
        print("\n警告: 环境变量 QWEN_API_KEY 未设置")
        print("请先设置API密钥，例如：")
        print("  export QWEN_API_KEY=sk-xxxxxxxxxxxx")
        print("或在代码中硬编码（不推荐）")
        return
    
    # 示例客户数据1：高风险客户
    customer1 = {
        "customer_id": "CUST001",
        "customer_name": "张三",
        "loan_amount": 500000,
        "risk_score": 75,
        "risk_level": "high",
        "customer_profile": {
            "age": 45,
            "credit_history": "曾有30-59天逾期记录",
            "debt_ratio": 0.65,
            "monthly_income": 8000,
            "open_credit_lines": 5,
            "late_payment_times": 2,
            "real_estate_loans": 1,
            "employment_length": "5年"
        },
        "risk_control_strategy": "高风险客户需提供房产或其他资产作为担保"
    }
    
    # 示例客户数据2：中等风险客户
    customer2 = {
        "customer_id": "CUST002",
        "customer_name": "李四",
        "loan_amount": 300000,
        "risk_score": 45,
        "risk_level": "medium",
        "customer_profile": {
            "age": 35,
            "credit_history": "无逾期记录",
            "debt_ratio": 0.45,
            "monthly_income": 12000,
            "open_credit_lines": 3,
            "late_payment_times": 0,
            "real_estate_loans": 1,
            "employment_length": "8年"
        },
        "risk_control_strategy": "中等风险客户可申请有条件批准，如提高首付比例"
    }
    
    # 示例客户数据3：低风险客户
    customer3 = {
        "customer_id": "CUST003",
        "customer_name": "王五",
        "loan_amount": 200000,
        "risk_score": 20,
        "risk_level": "low",
        "customer_profile": {
            "age": 32,
            "credit_history": "5年信用记录良好",
            "debt_ratio": 0.25,
            "monthly_income": 15000,
            "open_credit_lines": 2,
            "late_payment_times": 0,
            "real_estate_loans": 0,
            "employment_length": "10年"
        },
        "risk_control_strategy": "低风险客户可快速审批"
    }
    
    # 选择要演示的客户
    print("\n选择演示场景:")
    print("1. 高风险客户 (张三)")
    print("2. 中等风险客户 (李四)")
    print("3. 低风险客户 (王五)")
    print("4. 所有场景")
    
    choice = input("\n请输入选择 (1-4): ").strip()
    
    customers_to_demo = []
    if choice == "1":
        customers_to_demo = [customer1]
    elif choice == "2":
        customers_to_demo = [customer2]
    elif choice == "3":
        customers_to_demo = [customer3]
    elif choice == "4":
        customers_to_demo = [customer1, customer2, customer3]
    else:
        print("无效选择，默认演示高风险客户")
        customers_to_demo = [customer1]
    
    # 演示API调用
    use_stream = input("\n使用流式方式？(y/n，默认y): ").strip().lower() != 'n'
    
    for customer in customers_to_demo:
        print(f"\n\n{'*'*60}")
        print(f"演示客户: {customer['customer_name']}")
        print(f"{'*'*60}")
        
        if use_stream:
            generate_approval_opinion_stream(
                customer_id=customer["customer_id"],
                customer_name=customer["customer_name"],
                loan_amount=customer["loan_amount"],
                risk_score=customer["risk_score"],
                risk_level=customer["risk_level"],
                customer_profile=customer["customer_profile"],
                risk_control_strategy=customer["risk_control_strategy"]
            )
        else:
            generate_approval_opinion_sync(
                customer_id=customer["customer_id"],
                customer_name=customer["customer_name"],
                loan_amount=customer["loan_amount"],
                risk_score=customer["risk_score"],
                risk_level=customer["risk_level"],
                customer_profile=customer["customer_profile"],
                risk_control_strategy=customer["risk_control_strategy"]
            )
        
        input("\n按Enter继续下一个演示...")
    
    print("\n\n演示完成！")


if __name__ == "__main__":
    main()
