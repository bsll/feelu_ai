#!/usr/bin/env python3
"""
FeelU AI - 开发环境启动脚本
使用SQLite数据库，无需额外配置
"""

import os
import sys
import subprocess
from pathlib import Path

def create_directories():
    """创建必要的目录"""
    directories = ['uploads', 'models', 'logs', 'static']
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✓ 创建目录: {directory}")

def create_env_file():
    """创建环境变量文件"""
    env_content = """# FeelU AI - 开发环境配置

# 数据库配置
DATABASE_URL=sqlite:///./feelu_ai.db
REDIS_URL=redis://localhost:6379/0

# API配置
SECRET_KEY=dev-secret-key-12345
DEBUG=True

# 机器人配置
ROBOT_CAMERA_INDEX=0
ROBOT_MIC_INDEX=0
ROBOT_CAPTURE_INTERVAL=10

# 健康监测配置
WATER_REMINDER_INTERVAL=60
POSTURE_CHECK_INTERVAL=30
SITTING_WARNING_TIME=60
"""
    
    with open('.env', 'w', encoding='utf-8') as f:
        f.write(env_content)
    print("✓ 创建环境配置文件: .env")

def check_dependencies():
    """检查依赖"""
    try:
        import fastapi
        import uvicorn
        import sqlalchemy
        import opencv_python
        import mediapipe
        import whisper
        print("✓ 所有Python依赖已安装")
        return True
    except ImportError as e:
        print(f"✗ 缺少依赖: {e}")
        print("请运行: pip install -r requirements.txt")
        return False

def start_backend():
    """启动后端服务"""
    print("\n🚀 启动后端API服务...")
    try:
        subprocess.run([sys.executable, "backend/main.py"], check=True)
    except KeyboardInterrupt:
        print("\n后端服务已停止")
    except Exception as e:
        print(f"启动后端服务失败: {e}")

def start_robot():
    """启动机器人端"""
    print("\n🤖 启动机器人端...")
    try:
        subprocess.run([sys.executable, "robot/main.py"], check=True)
    except KeyboardInterrupt:
        print("\n机器人端已停止")
    except Exception as e:
        print(f"启动机器人端失败: {e}")

def main():
    """主函数"""
    print("🎯 FeelU AI - 智能私人助理系统")
    print("=" * 50)
    
    # 检查依赖
    if not check_dependencies():
        return
    
    # 创建目录和配置文件
    create_directories()
    create_env_file()
    
    print("\n📋 选择启动模式:")
    print("1. 启动后端API服务")
    print("2. 启动机器人端")
    print("3. 同时启动两者（需要两个终端）")
    
    choice = input("\n请选择 (1/2/3): ").strip()
    
    if choice == "1":
        start_backend()
    elif choice == "2":
        start_robot()
    elif choice == "3":
        print("\n📝 请打开两个终端窗口:")
        print("终端1: python start_dev.py 选择1")
        print("终端2: python start_dev.py 选择2")
    else:
        print("无效选择")

if __name__ == "__main__":
    main()
