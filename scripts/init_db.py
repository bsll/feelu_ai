#!/usr/bin/env python3
"""
FeelU AI - 数据库初始化脚本
使用SQLite数据库
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from backend.app.core.database import init_db
from backend.app.models.health_data import Base
from backend.app.core.database import engine
from loguru import logger

def init_sqlite_db():
    """初始化SQLite数据库"""
    try:
        # 确保数据库目录存在
        db_path = Path("feelu_ai.db")
        db_dir = db_path.parent
        db_dir.mkdir(exist_ok=True)
        
        # 创建所有表
        Base.metadata.create_all(bind=engine)
        logger.info("✓ SQLite数据库表创建成功")
        
        # 显示数据库信息
        if db_path.exists():
            size = db_path.stat().st_size
            logger.info(f"✓ 数据库文件: {db_path}")
            logger.info(f"✓ 数据库大小: {size} 字节")
        
        return True
        
    except Exception as e:
        logger.error(f"✗ 数据库初始化失败: {e}")
        return False

def create_sample_data():
    """创建示例数据（可选）"""
    try:
        from backend.app.core.database import SessionLocal
        from backend.app.models.health_data import HealthRecord, WaterIntake
        
        db = SessionLocal()
        
        # 创建示例健康记录
        sample_record = HealthRecord(
            user_id="default_user",
            record_type="water",
            value=250.0,
            description="示例喝水记录",
            confidence=0.9
        )
        
        db.add(sample_record)
        db.commit()
        
        logger.info("✓ 示例数据创建成功")
        db.close()
        
    except Exception as e:
        logger.warning(f"示例数据创建失败: {e}")

def main():
    """主函数"""
    print("🗄️  FeelU AI - 数据库初始化")
    print("=" * 40)
    
    # 初始化数据库
    if init_sqlite_db():
        print("✓ 数据库初始化完成")
        
        # 询问是否创建示例数据
        create_sample = input("\n是否创建示例数据? (y/n): ").strip().lower()
        if create_sample in ['y', 'yes']:
            create_sample_data()
        
        print("\n🎉 数据库准备就绪！")
        print("现在可以启动应用了:")
        print("python start_dev.py")
        
    else:
        print("✗ 数据库初始化失败")
        sys.exit(1)

if __name__ == "__main__":
    main()
