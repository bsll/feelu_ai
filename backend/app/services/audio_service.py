"""
音频处理服务
包含语音识别、语音合成等功能
"""

import whisper
import pyaudio
import wave
import numpy as np
import tempfile
import os
from typing import Dict, Optional, Tuple
from loguru import logger

from app.core.config import settings

class AudioService:
    """音频处理服务"""
    
    def __init__(self):
        """初始化音频处理服务"""
        # 初始化Whisper模型
        self.whisper_model = whisper.load_model(settings.WHISPER_MODEL_SIZE)
        
        # 音频录制参数
        self.CHUNK = 1024
        self.FORMAT = pyaudio.paInt16
        self.CHANNELS = 1
        self.RATE = 16000
        
        # 初始化PyAudio
        self.audio = pyaudio.PyAudio()
        
        logger.info("音频处理服务初始化完成")
    
    def record_audio(self, duration: int = 5, save_path: Optional[str] = None) -> str:
        """
        录制音频
        
        Args:
            duration: 录制时长（秒）
            save_path: 保存路径，如果为None则使用临时文件
            
        Returns:
            音频文件路径
        """
        try:
            if save_path is None:
                # 创建临时文件
                temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
                save_path = temp_file.name
                temp_file.close()
            
            # 打开音频流
            stream = self.audio.open(
                format=self.FORMAT,
                channels=self.CHANNELS,
                rate=self.RATE,
                input=True,
                frames_per_buffer=self.CHUNK
            )
            
            logger.info(f"开始录制音频，时长: {duration}秒")
            
            frames = []
            for i in range(0, int(self.RATE / self.CHUNK * duration)):
                data = stream.read(self.CHUNK)
                frames.append(data)
            
            # 停止录制
            stream.stop_stream()
            stream.close()
            
            # 保存音频文件
            with wave.open(save_path, 'wb') as wf:
                wf.setnchannels(self.CHANNELS)
                wf.setsampwidth(self.audio.get_sample_size(self.FORMAT))
                wf.setframerate(self.RATE)
                wf.writeframes(b''.join(frames))
            
            logger.info(f"音频录制完成，保存至: {save_path}")
            return save_path
            
        except Exception as e:
            logger.error(f"音频录制失败: {e}")
            raise
    
    def transcribe_audio(self, audio_path: str) -> Dict:
        """
        语音转文字
        
        Args:
            audio_path: 音频文件路径
            
        Returns:
            包含转写结果的字典
        """
        try:
            logger.info(f"开始转写音频: {audio_path}")
            
            # 使用Whisper进行转写
            result = self.whisper_model.transcribe(audio_path, language="zh")
            
            transcription = result["text"].strip()
            confidence = result.get("confidence", 0.0)
            
            logger.info(f"音频转写完成: {transcription}")
            
            return {
                "text": transcription,
                "confidence": confidence,
                "language": result.get("language", "zh"),
                "error": None
            }
            
        except Exception as e:
            logger.error(f"音频转写失败: {e}")
            return {
                "text": "",
                "confidence": 0.0,
                "language": "zh",
                "error": str(e)
            }
    
    def record_and_transcribe(self, duration: int = 5) -> Dict:
        """
        录制并转写音频
        
        Args:
            duration: 录制时长（秒）
            
        Returns:
            包含转写结果的字典
        """
        try:
            # 录制音频
            audio_path = self.record_audio(duration)
            
            # 转写音频
            result = self.transcribe_audio(audio_path)
            
            # 清理临时文件
            if os.path.exists(audio_path):
                os.unlink(audio_path)
            
            return result
            
        except Exception as e:
            logger.error(f"录制并转写失败: {e}")
            return {
                "text": "",
                "confidence": 0.0,
                "language": "zh",
                "error": str(e)
            }
    
    def detect_speech_intent(self, text: str) -> Dict:
        """
        检测语音意图
        
        Args:
            text: 转写的文本
            
        Returns:
            意图分析结果
        """
        try:
            text_lower = text.lower()
            
            # 定义意图关键词
            intents = {
                "water_query": ["喝水", "水", "喝了几次", "水量"],
                "posture_query": ["姿态", "驼背", "坐姿", "站姿"],
                "activity_query": ["活动", "运动", "站了几次", "坐了多久"],
                "health_query": ["健康", "身体状况", "感觉"],
                "reminder_set": ["提醒", "设置", "定时"],
                "greeting": ["你好", "早上好", "晚上好", "嗨"]
            }
            
            detected_intent = "unknown"
            confidence = 0.0
            
            for intent, keywords in intents.items():
                for keyword in keywords:
                    if keyword in text_lower:
                        detected_intent = intent
                        confidence = 0.8
                        break
                if detected_intent != "unknown":
                    break
            
            return {
                "intent": detected_intent,
                "confidence": confidence,
                "text": text,
                "error": None
            }
            
        except Exception as e:
            logger.error(f"意图检测失败: {e}")
            return {
                "intent": "unknown",
                "confidence": 0.0,
                "text": text,
                "error": str(e)
            }
    
    def generate_response(self, intent: str, context: Dict = None) -> str:
        """
        根据意图生成回复
        
        Args:
            intent: 检测到的意图
            context: 上下文信息
            
        Returns:
            生成的回复文本
        """
        try:
            responses = {
                "water_query": "今天您已经喝了{}次水，总共{}毫升。建议每天喝8杯水，约2000毫升。",
                "posture_query": "您的姿态检测显示{}。建议保持正确的坐姿，避免长时间驼背。",
                "activity_query": "今天您已经站立{}次，总活动时间{}分钟。建议每小时起身活动5分钟。",
                "health_query": "根据今天的监测数据，您的健康状况{}。继续保持良好的生活习惯！",
                "reminder_set": "好的，我已经为您设置了{}提醒。",
                "greeting": "您好！我是您的智能健康助理，有什么可以帮助您的吗？",
                "unknown": "抱歉，我没有理解您的意思。您可以问我关于喝水、姿态、活动等方面的问题。"
            }
            
            if intent in responses:
                template = responses[intent]
                
                # 根据上下文填充模板
                if context:
                    if intent == "water_query":
                        water_count = context.get("water_count", 0)
                        water_amount = context.get("water_amount", 0)
                        return template.format(water_count, water_amount)
                    elif intent == "posture_query":
                        posture_status = context.get("posture_status", "良好")
                        return template.format(posture_status)
                    elif intent == "activity_query":
                        stand_count = context.get("stand_count", 0)
                        activity_time = context.get("activity_time", 0)
                        return template.format(stand_count, activity_time)
                    elif intent == "health_query":
                        health_status = context.get("health_status", "良好")
                        return template.format(health_status)
                    elif intent == "reminder_set":
                        reminder_type = context.get("reminder_type", "喝水")
                        return template.format(reminder_type)
                    else:
                        return template
                else:
                    return template
            else:
                return responses["unknown"]
                
        except Exception as e:
            logger.error(f"回复生成失败: {e}")
            return "抱歉，我现在无法回答您的问题。"
    
    def process_voice_command(self, duration: int = 5) -> Dict:
        """
        处理语音指令的完整流程
        
        Args:
            duration: 录制时长（秒）
            
        Returns:
            完整的处理结果
        """
        try:
            # 录制并转写
            transcribe_result = self.record_and_transcribe(duration)
            
            if transcribe_result["error"]:
                return {
                    "success": False,
                    "text": "",
                    "intent": "unknown",
                    "response": "抱歉，我没有听清楚您说什么。",
                    "error": transcribe_result["error"]
                }
            
            # 检测意图
            intent_result = self.detect_speech_intent(transcribe_result["text"])
            
            # 生成回复
            response = self.generate_response(intent_result["intent"])
            
            return {
                "success": True,
                "text": transcribe_result["text"],
                "intent": intent_result["intent"],
                "response": response,
                "confidence": transcribe_result["confidence"],
                "error": None
            }
            
        except Exception as e:
            logger.error(f"语音指令处理失败: {e}")
            return {
                "success": False,
                "text": "",
                "intent": "unknown",
                "response": "抱歉，处理您的语音指令时出现了问题。",
                "error": str(e)
            }
    
    def __del__(self):
        """清理资源"""
        if hasattr(self, 'audio'):
            self.audio.terminate()

