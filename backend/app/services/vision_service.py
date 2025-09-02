"""
视觉分析服务
包含姿态检测、行为识别等功能
"""

import cv2
import numpy as np
import mediapipe as mp
from PIL import Image
import torch
import torchvision.transforms as transforms
from typing import Dict, List, Tuple, Optional
import json
from loguru import logger

from app.core.config import settings

class VisionService:
    """视觉分析服务"""
    
    def __init__(self):
        """初始化视觉分析服务"""
        self.mp_pose = mp.solutions.pose
        self.mp_drawing = mp.solutions.drawing_utils
        self.pose = self.mp_pose.Pose(
            static_image_mode=True,
            model_complexity=2,
            enable_segmentation=True,
            min_detection_confidence=0.5
        )
        
        # 初始化行为识别模型（这里使用预训练模型）
        self.behavior_model = self._load_behavior_model()
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
        
        logger.info("视觉分析服务初始化完成")
    
    def _load_behavior_model(self):
        """加载行为识别模型"""
        try:
            # 这里应该加载你的行为识别模型
            # 暂时返回None，后续可以集成具体的模型
            return None
        except Exception as e:
            logger.warning(f"行为识别模型加载失败: {e}")
            return None
    
    def analyze_posture(self, image_path: str) -> Dict:
        """
        分析姿态，检测是否驼背
        
        Args:
            image_path: 图片路径
            
        Returns:
            包含姿态分析结果的字典
        """
        try:
            # 读取图片
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"无法读取图片: {image_path}")
            
            # 转换为RGB
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            
            # 进行姿态检测
            results = self.pose.process(image_rgb)
            
            if not results.pose_landmarks:
                return {
                    "is_slouched": False,
                    "confidence": 0.0,
                    "keypoints": None,
                    "error": "未检测到人体姿态"
                }
            
            # 分析姿态
            is_slouched, confidence = self._analyze_slouch(results.pose_landmarks)
            
            # 提取关键点
            keypoints = self._extract_keypoints(results.pose_landmarks)
            
            return {
                "is_slouched": is_slouched,
                "confidence": confidence,
                "keypoints": keypoints,
                "error": None
            }
            
        except Exception as e:
            logger.error(f"姿态分析失败: {e}")
            return {
                "is_slouched": False,
                "confidence": 0.0,
                "keypoints": None,
                "error": str(e)
            }
    
    def _analyze_slouch(self, landmarks) -> Tuple[bool, float]:
        """
        分析是否驼背
        
        Args:
            landmarks: MediaPipe姿态关键点
            
        Returns:
            (是否驼背, 置信度)
        """
        try:
            # 获取关键点坐标
            left_shoulder = landmarks.landmark[self.mp_pose.PoseLandmark.LEFT_SHOULDER]
            right_shoulder = landmarks.landmark[self.mp_pose.PoseLandmark.RIGHT_SHOULDER]
            left_ear = landmarks.landmark[self.mp_pose.PoseLandmark.LEFT_EAR]
            right_ear = landmarks.landmark[self.mp_pose.PoseLandmark.RIGHT_EAR]
            
            # 计算肩膀中点
            shoulder_center_x = (left_shoulder.x + right_shoulder.x) / 2
            shoulder_center_y = (left_shoulder.y + right_shoulder.y) / 2
            
            # 计算耳朵中点
            ear_center_x = (left_ear.x + right_ear.x) / 2
            ear_center_y = (left_ear.y + right_ear.y) / 2
            
            # 计算头部前倾角度
            head_forward_angle = abs(ear_center_x - shoulder_center_x)
            
            # 判断是否驼背（头部前倾超过阈值）
            threshold = 0.1  # 可调整的阈值
            is_slouched = head_forward_angle > threshold
            
            # 计算置信度
            confidence = min(1.0, head_forward_angle / threshold)
            
            return is_slouched, confidence
            
        except Exception as e:
            logger.error(f"驼背分析失败: {e}")
            return False, 0.0
    
    def _extract_keypoints(self, landmarks) -> List[Dict]:
        """提取关键点坐标"""
        keypoints = []
        for i, landmark in enumerate(landmarks.landmark):
            keypoints.append({
                "id": i,
                "x": landmark.x,
                "y": landmark.y,
                "z": landmark.z,
                "visibility": landmark.visibility
            })
        return keypoints
    
    def analyze_behavior(self, image_path: str) -> Dict:
        """
        分析行为，识别喝水、进食等活动
        
        Args:
            image_path: 图片路径
            
        Returns:
            包含行为分析结果的字典
        """
        try:
            # 读取图片
            image = Image.open(image_path).convert('RGB')
            
            # 预处理图片
            input_tensor = self.transform(image).unsqueeze(0)
            
            # 这里应该使用实际的行为识别模型
            # 暂时返回模拟结果
            behavior_result = self._simulate_behavior_analysis(image_path)
            
            return behavior_result
            
        except Exception as e:
            logger.error(f"行为分析失败: {e}")
            return {
                "behavior_type": "unknown",
                "confidence": 0.0,
                "food_health_score": None,
                "description": f"分析失败: {str(e)}",
                "error": str(e)
            }
    
    def _simulate_behavior_analysis(self, image_path: str) -> Dict:
        """模拟行为分析（临时使用）"""
        # 这里应该集成实际的行为识别模型
        # 比如使用YOLO、ResNet等模型进行行为分类
        
        behaviors = [
            {"type": "drinking", "confidence": 0.8, "health_score": None},
            {"type": "eating", "confidence": 0.7, "health_score": 0.6},
            {"type": "working", "confidence": 0.9, "health_score": None},
            {"type": "resting", "confidence": 0.6, "health_score": None}
        ]
        
        # 随机选择一个行为（实际应该用模型预测）
        import random
        behavior = random.choice(behaviors)
        
        descriptions = {
            "drinking": "检测到喝水行为",
            "eating": "检测到进食行为",
            "working": "检测到工作状态",
            "resting": "检测到休息状态"
        }
        
        return {
            "behavior_type": behavior["type"],
            "confidence": behavior["confidence"],
            "food_health_score": behavior["health_score"],
            "description": descriptions.get(behavior["type"], "未知行为"),
            "error": None
        }
    
    def detect_water_intake(self, image_path: str) -> Dict:
        """
        检测喝水行为
        
        Args:
            image_path: 图片路径
            
        Returns:
            喝水检测结果
        """
        try:
            # 这里应该使用专门的喝水检测模型
            # 可以通过检测水杯、水瓶等物体来判断
            
            result = self.analyze_behavior(image_path)
            
            if result["behavior_type"] == "drinking":
                return {
                    "detected": True,
                    "confidence": result["confidence"],
                    "amount_ml": 250,  # 默认一杯水250ml
                    "description": "检测到喝水行为"
                }
            else:
                return {
                    "detected": False,
                    "confidence": 0.0,
                    "amount_ml": 0,
                    "description": "未检测到喝水行为"
                }
                
        except Exception as e:
            logger.error(f"喝水检测失败: {e}")
            return {
                "detected": False,
                "confidence": 0.0,
                "amount_ml": 0,
                "description": f"检测失败: {str(e)}"
            }
    
    def analyze_food_health(self, image_path: str) -> Dict:
        """
        分析食物健康程度
        
        Args:
            image_path: 图片路径
            
        Returns:
            食物健康分析结果
        """
        try:
            # 这里应该使用食物识别和营养分析模型
            # 比如使用Food101数据集训练的模型
            
            result = self.analyze_behavior(image_path)
            
            if result["behavior_type"] == "eating":
                health_score = result.get("food_health_score", 0.5)
                
                if health_score > 0.7:
                    health_level = "健康"
                    suggestion = "继续保持健康的饮食习惯"
                elif health_score > 0.4:
                    health_level = "一般"
                    suggestion = "建议增加蔬菜水果的摄入"
                else:
                    health_level = "不健康"
                    suggestion = "建议减少高油高盐食物的摄入"
                
                return {
                    "health_score": health_score,
                    "health_level": health_level,
                    "suggestion": suggestion,
                    "description": result["description"]
                }
            else:
                return {
                    "health_score": None,
                    "health_level": "未检测到进食",
                    "suggestion": "",
                    "description": "未检测到进食行为"
                }
                
        except Exception as e:
            logger.error(f"食物健康分析失败: {e}")
            return {
                "health_score": None,
                "health_level": "分析失败",
                "suggestion": "",
                "description": f"分析失败: {str(e)}"
            }

