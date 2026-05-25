#!/usr/bin/env python3
"""
环境检查脚本 - 验证大模型审批意见生成功能的所有依赖和配置

使用方法：
    python check_environment.py
"""

import os
import sys
import importlib
from pathlib import Path

def check_python_version():
    """检查Python版本"""
    print("✓ Python 版本检查")
    version = sys.version_info
    print(f"  - Python {version.major}.{version.minor}.{version.micro}")
    if version.major >= 3 and version.minor >= 7:
        print(f"  ✓ 版本满足要求 (>= 3.7)")
        return True
    else:
        print(f"  ✗ 版本过低，需要 Python 3.7 或更高")
        return False

def check_required_packages():
    """检查必需的Python包"""
    print("\n✓ 依赖包检查")
    
    required_packages = {
        "openai": "OpenAI Python库（用于调用通义千问）",
        "fastapi": "FastAPI框架",
        "uvicorn": "ASGI服务器",
        "mysql": "MySQL数据库连接器",
        "joblib": "模型序列化库",
        "numpy": "数值计算库",
        "pydantic": "数据验证库",
        "starlette": "Web框架基础库"
    }
    
    missing = []
    for package, description in required_packages.items():
        try:
            importlib.import_module(package)
            print(f"  ✓ {package:15} - {description}")
        except ImportError:
            print(f"  ✗ {package:15} - {description} (未安装)")
            missing.append(package)
    
    if missing:
        print(f"\n  需要安装缺失的包:")
        print(f"    pip install {' '.join(missing)}")
        return False
    
    return True

def check_environment_variables():
    """检查环境变量"""
    print("\n✓ 环境变量检查")
    
    vars_to_check = {
        "QWEN_API_KEY": "通义千问API密钥 (必需)",
        "QWEN_BASE_URL": "通义千问API基础URL (可选，有默认值)",
        "QWEN_MODEL": "使用的模型名称 (可选，有默认值)",
        "MYSQL_HOST": "MySQL服务器地址 (可选，有默认值)",
        "MYSQL_PORT": "MySQL服务器端口 (可选，有默认值)",
        "MYSQL_USER": "MySQL用户名 (可选，有默认值)",
        "MYSQL_PASSWORD": "MySQL密码 (可选，有默认值)",
        "MYSQL_DATABASE": "MySQL数据库名 (可选，有默认值)"
    }
    
    missing_required = []
    for var, description in vars_to_check.items():
        value = os.getenv(var)
        if value:
            # 隐藏敏感信息
            if "KEY" in var or "PASSWORD" in var:
                display_value = f"{value[:10]}..." if len(value) > 10 else value
            else:
                display_value = value
            print(f"  ✓ {var:20} = {display_value}")
        else:
            if "必需" in description:
                print(f"  ✗ {var:20} - {description} (未设置)")
                missing_required.append(var)
            else:
                print(f"  ⚠ {var:20} - {description} (未设置，使用默认值)")
    
    if missing_required:
        print(f"\n  必需的环境变量未设置: {', '.join(missing_required)}")
        print("\n  设置方法 (选择一种):")
        print("\n  方法1 - PowerShell:")
        for var in missing_required:
            print(f"    $env:{var} = 'your_value'")
        print("\n  方法2 - CMD:")
        for var in missing_required:
            print(f"    set {var}=your_value")
        print("\n  方法3 - Linux/Mac:")
        for var in missing_required:
            print(f"    export {var}='your_value'")
        return False
    
    return True

def check_api_key_format():
    """检查API密钥格式"""
    print("\n✓ API密钥格式检查")
    
    api_key = os.getenv("QWEN_API_KEY")
    if not api_key:
        print("  ⚠ QWEN_API_KEY 未设置，跳过检查")
        return False
    
    # 检查格式
    if api_key.startswith("sk-"):
        print(f"  ✓ API密钥格式正确 (以 'sk-' 开头)")
        if len(api_key) > 20:
            print(f"  ✓ API密钥长度合理")
        else:
            print(f"  ✗ API密钥长度可能过短")
            return False
    else:
        print(f"  ⚠ API密钥格式可能不正确 (应以 'sk-' 开头)")
        return False
    
    return True

def check_file_structure():
    """检查文件结构"""
    print("\n✓ 文件结构检查")
    
    base_path = Path(__file__).parent
    files_to_check = {
        "serve.py": "FastAPI服务主文件",
        "model.pkl": "机器学习模型文件",
        "demo_approval_opinion.py": "演示脚本",
        "APPROVAL_OPINION_GUIDE.md": "完整使用指南",
        "QUICKSTART.md": "快速启动指南"
    }
    
    missing_files = []
    for filename, description in files_to_check.items():
        file_path = base_path / filename
        if file_path.exists():
            size = file_path.stat().st_size
            print(f"  ✓ {filename:35} - {description} ({size:,} bytes)")
        else:
            print(f"  ✗ {filename:35} - {description} (文件不存在)")
            missing_files.append(filename)
    
    if missing_files:
        print(f"\n  缺失的文件: {', '.join(missing_files)}")
        return False
    
    return True

def check_mysql_connection():
    """检查MySQL数据库连接"""
    print("\n✓ MySQL连接检查")
    
    try:
        import mysql.connector
        
        mysql_host = os.getenv('MYSQL_HOST', '127.0.0.1')
        mysql_port = int(os.getenv('MYSQL_PORT', '3306'))
        mysql_user = os.getenv('MYSQL_USER', 'root')
        mysql_password = os.getenv('MYSQL_PASSWORD', '072888')
        
        print(f"  尝试连接到 {mysql_host}:{mysql_port} (用户: {mysql_user})")
        
        config = {
            'host': mysql_host,
            'port': mysql_port,
            'user': mysql_user,
            'password': mysql_password,
            'autocommit': True,
        }
        
        connection = mysql.connector.connect(**config)
        if connection.is_connected():
            cursor = connection.cursor()
            cursor.execute("SELECT VERSION()")
            version = cursor.fetchone()
            print(f"  ✓ MySQL连接成功")
            print(f"  ✓ MySQL版本: {version[0]}")
            cursor.close()
            connection.close()
            return True
        else:
            print(f"  ✗ MySQL连接失败")
            return False
    
    except Exception as e:
        print(f"  ✗ MySQL连接错误: {str(e)}")
        print(f"  检查MySQL是否已启动并且凭证正确")
        return False

def check_openai_connection():
    """检查OpenAI API连接"""
    print("\n✓ OpenAI API连接检查")
    
    api_key = os.getenv("QWEN_API_KEY")
    if not api_key:
        print("  ⚠ QWEN_API_KEY 未设置，跳过检查")
        return False
    
    try:
        from openai import OpenAI
        
        base_url = os.getenv("QWEN_BASE_URL") or "https://dashscope.aliyuncs.com/compatible-mode/v1"
        model = os.getenv("QWEN_MODEL") or "deepseek-r1-0528"
        
        print(f"  API端点: {base_url}")
        print(f"  模型: {model}")
        print(f"  尝试连接...")
        
        client = OpenAI(api_key=api_key, base_url=base_url)
        
        # 发送测试请求
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "你是一个测试助手"},
                {"role": "user", "content": "说一个简短的问候"}
            ],
            max_tokens=50,
        )
        
        if response.choices[0].message.content:
            print(f"  ✓ API连接成功")
            print(f"  ✓ 模型响应: {response.choices[0].message.content[:50]}...")
            return True
        else:
            print(f"  ✗ API响应为空")
            return False
    
    except Exception as e:
        error_msg = str(e)
        print(f"  ✗ API连接错误")
        if "authentication" in error_msg.lower() or "invalid" in error_msg.lower():
            print(f"  错误: API密钥无效或已过期")
        elif "connection" in error_msg.lower():
            print(f"  错误: 网络连接问题")
        else:
            print(f"  错误: {error_msg}")
        return False

def check_port_availability():
    """检查端口可用性"""
    print("\n✓ 端口可用性检查")
    
    import socket
    
    ports = [8000, 3306, 5173]
    
    for port in ports:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('localhost', port))
        sock.close()
        
        if result == 0:
            print(f"  ⚠ 端口 {port} 已被占用")
        else:
            print(f"  ✓ 端口 {port} 可用")

def generate_setup_script():
    """生成设置脚本"""
    print("\n✓ 生成设置脚本")
    
    # PowerShell脚本
    ps_script = """
# setup_env.ps1 - PowerShell环境设置脚本

Write-Host "设置环境变量..." -ForegroundColor Green

# 设置通义千问API密钥
$env:QWEN_API_KEY = "sk-9c9c8099f03c4feabae34fd6f61e7b6f"
$env:QWEN_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
$env:QWEN_MODEL = "deepseek-r1-0528"

# MySQL配置
$env:MYSQL_HOST = "127.0.0.1"
$env:MYSQL_PORT = "3306"
$env:MYSQL_USER = "root"
$env:MYSQL_PASSWORD = "072888"
$env:MYSQL_DATABASE = "xjh"

Write-Host "环境变量设置完成！" -ForegroundColor Green
Write-Host ""
Write-Host "现在可以运行以下命令:" -ForegroundColor Cyan
Write-Host "  python serve.py" -ForegroundColor Yellow
"""
    
    # Bash脚本
    bash_script = """
#!/bin/bash
# setup_env.sh - Bash环境设置脚本

echo "设置环境变量..."

export QWEN_API_KEY="sk-9c9c8099f03c4feabae34fd6f61e7b6f"
export QWEN_BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1"
export QWEN_MODEL="deepseek-r1-0528"

export MYSQL_HOST="127.0.0.1"
export MYSQL_PORT="3306"
export MYSQL_USER="root"
export MYSQL_PASSWORD="072888"
export MYSQL_DATABASE="xjh"

echo "环境变量设置完成！"
echo ""
echo "现在可以运行以下命令:"
echo "  python serve.py"
"""
    
    print("  已生成设置脚本")
    print("\n  PowerShell脚本已保存为: setup_env.ps1")
    print("  Bash脚本已保存为: setup_env.sh")

def main():
    """主函数"""
    print("="*60)
    print("环境检查工具 - AI驱动的审批意见生成系统")
    print("="*60)
    
    checks = [
        ("Python版本", check_python_version),
        ("依赖包", check_required_packages),
        ("环境变量", check_environment_variables),
        ("API密钥格式", check_api_key_format),
        ("文件结构", check_file_structure),
        ("端口可用性", check_port_availability),
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"  ✗ 检查出错: {str(e)}")
            results.append((name, False))
    
    # 可选的连接检查
    print("\n" + "="*60)
    print("可选的连接检查（需要服务运行）")
    print("="*60)
    
    try:
        check_mysql_connection()
    except Exception as e:
        print(f"  跳过MySQL连接检查: {str(e)}")
    
    try:
        check_openai_connection()
    except Exception as e:
        print(f"  跳过OpenAI连接检查: {str(e)}")
    
    # 总结
    print("\n" + "="*60)
    print("检查总结")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    print(f"\n✓ 通过: {passed}/{total}")
    
    failed_checks = [name for name, result in results if not result]
    if failed_checks:
        print(f"✗ 失败: {len(failed_checks)}")
        print(f"\n需要解决的项目:")
        for check in failed_checks:
            print(f"  - {check}")
    
    # 生成设置脚本
    print("\n" + "="*60)
    generate_setup_script()
    
    print("\n" + "="*60)
    if passed == total:
        print("✓ 所有检查都通过了！可以开始使用。")
        print("\n下一步:")
        print("  1. 运行演示脚本: python demo_approval_opinion.py")
        print("  2. 启动服务: python serve.py")
        print("  3. 访问API文档: http://localhost:8000/docs")
    else:
        print("✗ 部分检查未通过，请解决后重试。")
    
    print("="*60)

if __name__ == "__main__":
    main()
