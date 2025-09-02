"""
配置文件
"""

import os
from typing import Optional
from pydantic import BaseSettings

class Settings(BaseSettings):
    """应用配置"""
    
    # 基础配置
    APP_NAME: str = "FeelU AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # 数据库配置
    DATABASE_URL: str = "sqlite:///./feelu_ai.db"
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # API配置
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = "your-secret-key-here"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    
    # 机器人配置
    ROBOT_CAMERA_INDEX: int = 0
    ROBOT_MIC_INDEX: int = 0
    ROBOT_CAPTURE_INTERVAL: int = 10  # 拍照间隔（秒）
    
    # 模型配置
    POSE_MODEL_PATH: str = "models/pose_detection.pth"
    BEHAVIOR_MODEL_PATH: str = "models/behavior_recognition.pth"
    WHISPER_MODEL_SIZE: str = "base"  # tiny, base, small, medium, large
    
    # 健康监测配置
    WATER_REMINDER_INTERVAL: int = 60  # 喝水提醒间隔（分钟）
    POSTURE_CHECK_INTERVAL: int = 30   # 姿态检查间隔（秒）
    SITTING_WARNING_TIME: int = 60     # 久坐警告时间（分钟）
    
    # 文件存储配置
    UPLOAD_DIR: str = "uploads"
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    
    # 第三方API配置
    OPENAI_API_KEY: Optional[str] = None
    AZURE_SPEECH_KEY: Optional[str] = None
    AZURE_SPEECH_REGION: Optional[str] = None
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# 创建全局配置实例
settings = Settings()

# 确保必要的目录存在
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs("models", exist_ok=True)
os.makedirs("logs", exist_ok=True)

