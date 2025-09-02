"""
FeelU AI - 机器人端主程序
运行在地瓜机器人RDK S100上
"""

import cv2
import time
import threading
import schedule
import requests
import json
import os
from datetime import datetime
from typing import Dict, Optional
from loguru import logger

from app.services.vision_service import VisionService
from app.services.audio_service import AudioService
from app.core.config import settings

class RobotController:
    """机器人控制器"""
    
    def __init__(self):
        """初始化机器人控制器"""
        self.api_base_url = "http://localhost:8000/api"
        self.user_id = "default_user"
        
        # 初始化服务
        self.vision_service = VisionService()
        self.audio_service = AudioService()
        
        # 初始化摄像头
        self.camera = cv2.VideoCapture(settings.ROBOT_CAMERA_INDEX)
        if not self.camera.isOpened():
            logger.error("无法打开摄像头")
            raise RuntimeError("摄像头初始化失败")
        
        # 状态标志
        self.is_running = False
        self.is_capturing = False
        
        # 确保上传目录存在
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        
        logger.info("机器人控制器初始化完成")
    
    def capture_image(self) -> Optional[str]:
        """
        拍摄图片
        
        Returns:
            图片保存路径，失败返回None
        """
        try:
            ret, frame = self.camera.read()
            if not ret:
                logger.error("无法读取摄像头画面")
                return None
            
            # 生成文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"capture_{timestamp}.jpg"
            filepath = os.path.join(settings.UPLOAD_DIR, filename)
            
            # 保存图片
            cv2.imwrite(filepath, frame)
            logger.info(f"图片已保存: {filepath}")
            
            return filepath
            
        except Exception as e:
            logger.error(f"拍照失败: {e}")
            return None
    
    def analyze_image(self, image_path: str) -> Dict:
        """
        分析图片
        
        Args:
            image_path: 图片路径
            
        Returns:
            分析结果
        """
        try:
            results = {}
            
            # 姿态分析
            posture_result = self.vision_service.analyze_posture(image_path)
            results["posture"] = posture_result
            
            # 行为分析
            behavior_result = self.vision_service.analyze_behavior(image_path)
            results["behavior"] = behavior_result
            
            # 喝水检测
            water_result = self.vision_service.detect_water_intake(image_path)
            results["water"] = water_result
            
            # 食物健康分析
            food_result = self.vision_service.analyze_food_health(image_path)
            results["food"] = food_result
            
            return results
            
        except Exception as e:
            logger.error(f"图片分析失败: {e}")
            return {"error": str(e)}
    
    def send_to_api(self, endpoint: str, data: Dict) -> bool:
        """
        发送数据到API服务
        
        Args:
            endpoint: API端点
            data: 要发送的数据
            
        Returns:
            是否发送成功
        """
        try:
            url = f"{self.api_base_url}/{endpoint}"
            response = requests.post(url, json=data, timeout=10)
            
            if response.status_code == 200:
                logger.info(f"数据发送成功: {endpoint}")
                return True
            else:
                logger.error(f"API请求失败: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"发送数据失败: {e}")
            return False
    
    def process_capture(self):
        """处理一次拍照和分析"""
        try:
            # 拍照
            image_path = self.capture_image()
            if not image_path:
                return
            
            # 分析图片
            analysis_results = self.analyze_image(image_path)
            
            # 准备发送的数据
            data = {
                "user_id": self.user_id,
                "image_path": image_path,
                "timestamp": datetime.now().isoformat(),
                "analysis": analysis_results
            }
            
            # 发送到API
            self.send_to_api("vision/analyze", data)
            
            # 处理特殊事件
            self.handle_special_events(analysis_results)
            
        except Exception as e:
            logger.error(f"处理拍照失败: {e}")
    
    def handle_special_events(self, analysis_results: Dict):
        """处理特殊事件（如检测到驼背、喝水等）"""
        try:
            # 检查姿态
            if "posture" in analysis_results:
                posture = analysis_results["posture"]
                if posture.get("is_slouched", False):
                    logger.warning("检测到驼背姿态！")
                    # 可以在这里添加提醒逻辑，比如播放语音提醒
            
            # 检查喝水
            if "water" in analysis_results:
                water = analysis_results["water"]
                if water.get("detected", False):
                    logger.info("检测到喝水行为")
                    # 记录喝水数据
                    water_data = {
                        "user_id": self.user_id,
                        "amount_ml": water.get("amount_ml", 250),
                        "source": "detected"
                    }
                    self.send_to_api("health/water", water_data)
            
            # 检查食物健康
            if "food" in analysis_results:
                food = analysis_results["food"]
                if food.get("health_score") is not None:
                    logger.info(f"食物健康评分: {food.get('health_score')}")
                    # 可以在这里添加健康建议
            
        except Exception as e:
            logger.error(f"处理特殊事件失败: {e}")
    
    def start_voice_listening(self):
        """开始语音监听"""
        try:
            logger.info("开始语音监听...")
            
            while self.is_running:
                # 处理语音指令
                result = self.audio_service.process_voice_command(duration=5)
                
                if result["success"]:
                    logger.info(f"语音识别: {result['text']}")
                    logger.info(f"意图: {result['intent']}")
                    logger.info(f"回复: {result['response']}")
                    
                    # 发送语音交互数据到API
                    voice_data = {
                        "user_id": self.user_id,
                        "text": result["text"],
                        "intent": result["intent"],
                        "response": result["response"],
                        "confidence": result["confidence"],
                        "timestamp": datetime.now().isoformat()
                    }
                    self.send_to_api("assistant/voice", voice_data)
                
                time.sleep(1)  # 避免过于频繁的监听
                
        except Exception as e:
            logger.error(f"语音监听失败: {e}")
    
    def start_capture_loop(self):
        """开始拍照循环"""
        try:
            logger.info("开始定期拍照...")
            
            while self.is_running:
                if not self.is_capturing:
                    time.sleep(1)
                    continue
                
                # 拍照并分析
                self.process_capture()
                
                # 等待下次拍照
                time.sleep(settings.ROBOT_CAPTURE_INTERVAL)
                
        except Exception as e:
            logger.error(f"拍照循环失败: {e}")
    
    def start(self):
        """启动机器人"""
        try:
            self.is_running = True
            self.is_capturing = True
            
            logger.info("启动FeelU AI机器人...")
            
            # 启动拍照线程
            capture_thread = threading.Thread(target=self.start_capture_loop)
            capture_thread.daemon = True
            capture_thread.start()
            
            # 启动语音监听线程
            voice_thread = threading.Thread(target=self.start_voice_listening)
            voice_thread.daemon = True
            voice_thread.start()
            
            # 设置定时任务
            self.setup_schedules()
            
            logger.info("机器人启动完成，开始工作...")
            
            # 主循环
            try:
                while self.is_running:
                    time.sleep(1)
            except KeyboardInterrupt:
                logger.info("收到停止信号，正在关闭...")
                self.stop()
                
        except Exception as e:
            logger.error(f"启动失败: {e}")
            self.stop()
    
    def setup_schedules(self):
        """设置定时任务"""
        # 每小时提醒喝水
        schedule.every().hour.do(self.remind_water)
        
        # 每30分钟检查久坐
        schedule.every(30).minutes.do(self.check_sitting)
        
        # 启动定时任务线程
        def run_schedules():
            while self.is_running:
                schedule.run_pending()
                time.sleep(60)
        
        schedule_thread = threading.Thread(target=run_schedules)
        schedule_thread.daemon = True
        schedule_thread.start()
    
    def remind_water(self):
        """提醒喝水"""
        try:
            logger.info("提醒：该喝水了！")
            # 这里可以添加语音提醒
            reminder_data = {
                "user_id": self.user_id,
                "type": "water_reminder",
                "message": "该喝水了！建议每天喝8杯水。",
                "timestamp": datetime.now().isoformat()
            }
            self.send_to_api("assistant/reminder", reminder_data)
            
        except Exception as e:
            logger.error(f"喝水提醒失败: {e}")
    
    def check_sitting(self):
        """检查久坐"""
        try:
            logger.info("检查久坐状态...")
            # 这里可以添加久坐检测逻辑
            sitting_data = {
                "user_id": self.user_id,
                "type": "sitting_check",
                "message": "建议起身活动5分钟。",
                "timestamp": datetime.now().isoformat()
            }
            self.send_to_api("assistant/reminder", sitting_data)
            
        except Exception as e:
            logger.error(f"久坐检查失败: {e}")
    
    def stop(self):
        """停止机器人"""
        try:
            logger.info("正在停止机器人...")
            
            self.is_running = False
            self.is_capturing = False
            
            # 释放摄像头
            if hasattr(self, 'camera'):
                self.camera.release()
            
            logger.info("机器人已停止")
            
        except Exception as e:
            logger.error(f"停止失败: {e}")

def main():
    """主函数"""
    try:
        # 配置日志
        logger.add("logs/robot.log", rotation="1 day", retention="7 days")
        
        # 创建并启动机器人
        robot = RobotController()
        robot.start()
        
    except Exception as e:
        logger.error(f"程序启动失败: {e}")

if __name__ == "__main__":
    main()

