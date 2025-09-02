"""
健康数据模型
"""

from sqlalchemy import Column, Integer, String, DateTime, Float, Text, Boolean
from sqlalchemy.sql import func
from app.core.database import Base

class HealthRecord(Base):
    """健康记录表"""
    __tablename__ = "health_records"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(50), index=True, nullable=False)
    record_type = Column(String(50), nullable=False)  # water, posture, activity, food
    value = Column(Float, nullable=True)
    description = Column(Text, nullable=True)
    image_path = Column(String(255), nullable=True)
    confidence = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class PostureAnalysis(Base):
    """姿态分析表"""
    __tablename__ = "posture_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(50), index=True, nullable=False)
    image_path = Column(String(255), nullable=False)
    is_slouched = Column(Boolean, nullable=False)
    confidence = Column(Float, nullable=False)
    keypoints = Column(Text, nullable=True)  # JSON格式的关键点数据
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class BehaviorAnalysis(Base):
    """行为分析表"""
    __tablename__ = "behavior_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(50), index=True, nullable=False)
    image_path = Column(String(255), nullable=False)
    behavior_type = Column(String(50), nullable=False)  # drinking, eating, working, etc.
    confidence = Column(Float, nullable=False)
    food_health_score = Column(Float, nullable=True)  # 食物健康评分
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class WaterIntake(Base):
    """喝水记录表"""
    __tablename__ = "water_intakes"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(50), index=True, nullable=False)
    amount_ml = Column(Integer, nullable=False, default=250)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    source = Column(String(50), nullable=False)  # manual, detected, reminder

class ActivitySession(Base):
    """活动会话表"""
    __tablename__ = "activity_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(50), index=True, nullable=False)
    activity_type = Column(String(50), nullable=False)  # sitting, standing, walking
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True), nullable=True)
    duration_minutes = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

