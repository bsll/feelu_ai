"""
FeelU AI - 智能私人助理系统
API服务主程序
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
from loguru import logger

from app.routers import health, vision, audio, assistant
from app.core.config import settings
from app.core.database import init_db

# 创建FastAPI应用
app = FastAPI(
    title="FeelU AI - 智能私人助理系统",
    description="基于地瓜机器人RDK S100的多模态私人助理系统",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境中应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件
app.mount("/static", StaticFiles(directory="static"), name="static")

# 注册路由
app.include_router(health.router, prefix="/api/health", tags=["健康检查"])
app.include_router(vision.router, prefix="/api/vision", tags=["视觉分析"])
app.include_router(audio.router, prefix="/api/audio", tags=["音频处理"])
app.include_router(assistant.router, prefix="/api/assistant", tags=["智能助理"])

@app.on_event("startup")
async def startup_event():
    """应用启动时的初始化"""
    logger.info("启动FeelU AI智能私人助理系统...")
    await init_db()
    logger.info("数据库初始化完成")

@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时的清理"""
    logger.info("关闭FeelU AI智能私人助理系统...")

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "FeelU AI智能私人助理系统",
        "version": "1.0.0",
        "status": "running"
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

