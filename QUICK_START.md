# FeelU AI - 快速开始指南

## 项目简介

FeelU AI是一个基于地瓜机器人RDK S100的智能私人助理系统，具备以下核心功能：

- 🎯 **姿态检测**：实时监测坐姿，提醒驼背
- 🥤 **喝水提醒**：自动检测喝水行为，统计饮水量
- 🍽️ **饮食分析**：识别食物类型，评估健康程度
- 🗣️ **语音交互**：支持语音查询健康数据
- 📊 **健康管理**：数据可视化，健康建议

## 系统要求

### 硬件要求
- 地瓜机器人RDK S100
- 摄像头（内置或外接）
- 麦克风（内置或外接）
- 至少4GB内存
- 至少10GB存储空间

### 软件要求
- Python 3.9+
- SQLite 3 (Python内置)
- Redis 6+ (可选，用于缓存)
- Ubuntu 20.04+ (推荐)

## 快速安装

### 1. 克隆项目
```bash
git clone <repository-url>
cd feelu_ai
```

### 2. 安装依赖
```bash
# 安装系统依赖
sudo apt update
sudo apt install python3-pip python3-venv postgresql postgresql-contrib redis-server

# 创建虚拟环境
python3 -m venv feelu_env
source feelu_env/bin/activate

# 安装Python依赖
pip install -r requirements.txt
```

### 3. 配置数据库
```bash
# SQLite数据库会自动创建，无需额外配置

# 启动Redis（可选，用于缓存）
sudo systemctl start redis-server
sudo systemctl enable redis-server
```

### 4. 配置环境变量
```bash
# 复制环境变量模板
cp .env.example .env

# 编辑配置文件
nano .env
```

主要配置项：
```env
# 数据库配置
DATABASE_URL=sqlite:///./feelu_ai.db
REDIS_URL=redis://localhost:6379/0

# 机器人配置
ROBOT_CAMERA_INDEX=0
ROBOT_MIC_INDEX=0
ROBOT_CAPTURE_INTERVAL=10

# 健康监测配置
WATER_REMINDER_INTERVAL=60
POSTURE_CHECK_INTERVAL=30
```

### 5. 初始化数据库
```bash
# 初始化SQLite数据库
python scripts/init_db.py
```

### 6. 运行系统
```bash
# 使用开发启动脚本（推荐）
python start_dev.py

# 或者手动启动
# 启动API服务
python backend/main.py

# 新开终端，启动机器人端
python robot/main.py
```

## 使用说明

### 基本功能

#### 1. 姿态检测
系统会每10秒拍摄一张照片，自动分析你的坐姿：
- ✅ 正确坐姿：保持良好
- ⚠️ 驼背检测：会收到提醒

#### 2. 喝水检测
当检测到你喝水时，系统会：
- 自动记录喝水次数
- 统计饮水量
- 定时提醒喝水

#### 3. 语音交互
你可以通过语音询问：
- "我今天喝了几次水？"
- "我的姿态怎么样？"
- "我坐了多久了？"

#### 4. 健康数据查看
访问 `http://localhost:8000/docs` 查看API文档和数据。

### 高级功能

#### 1. 自定义配置
编辑 `backend/app/core/config.py` 调整：
- 拍照间隔时间
- 提醒频率
- 检测灵敏度

#### 2. 模型优化
- 姿态检测：调整 `threshold` 参数
- 行为识别：训练自定义模型
- 语音识别：使用更大的Whisper模型

#### 3. 数据导出
```bash
# 导出健康数据
python scripts/export_data.py --user_id default_user --format csv
```

## 故障排除

### 常见问题

#### 1. 摄像头无法打开
```bash
# 检查摄像头设备
ls /dev/video*

# 测试摄像头
python -c "import cv2; cap = cv2.VideoCapture(0); print(cap.isOpened())"
```

#### 2. 麦克风无法使用
```bash
# 检查音频设备
python -c "import pyaudio; p = pyaudio.PyAudio(); print(p.get_device_count())"
```

#### 3. 数据库连接失败
```bash
# 检查SQLite数据库文件
ls -la feelu_ai.db

# 检查数据库权限
python3 -c "import sqlite3; conn = sqlite3.connect('feelu_ai.db'); print('数据库连接成功')"
```

#### 4. 模型加载失败
```bash
# 检查模型文件
ls models/

# 重新下载模型
python scripts/download_models.py
```

### 日志查看
```bash
# 查看API服务日志
tail -f logs/api.log

# 查看机器人端日志
tail -f logs/robot.log

# 查看系统日志
sudo journalctl -u feelu-ai.service -f
```

## 开发指南

### 项目结构
```
feelu_ai/
├── backend/                 # 后端API服务
│   ├── app/
│   │   ├── core/           # 核心配置
│   │   ├── models/         # 数据模型
│   │   ├── routers/        # API路由
│   │   └── services/       # 业务服务
│   └── main.py
├── robot/                  # 机器人端程序
│   └── main.py
├── frontend/               # 前端界面（待开发）
├── models/                 # 模型文件
├── uploads/                # 上传文件
├── logs/                   # 日志文件
└── scripts/                # 工具脚本
```

### 添加新功能

#### 1. 添加新的检测功能
```python
# 在 backend/app/services/vision_service.py 中添加
def detect_new_behavior(self, image_path: str) -> Dict:
    # 实现新的检测逻辑
    pass
```

#### 2. 添加新的API端点
```python
# 在 backend/app/routers/ 中创建新路由
@router.post("/new-feature")
async def new_feature(data: NewFeatureRequest):
    # 实现新的API逻辑
    pass
```

#### 3. 添加新的数据模型
```python
# 在 backend/app/models/ 中添加
class NewModel(Base):
    __tablename__ = "new_table"
    # 定义字段
```

### 测试
```bash
# 运行单元测试
pytest tests/

# 运行集成测试
pytest tests/integration/

# 运行性能测试
python scripts/performance_test.py
```

## 部署指南

### 生产环境部署
```bash
# 使用部署脚本
chmod +x deploy.sh
./deploy.sh

# 启动服务
sudo systemctl start feelu-ai.service
sudo systemctl start feelu-robot.service

# 检查状态
sudo systemctl status feelu-ai.service
sudo systemctl status feelu-robot.service
```

### Docker部署
```bash
# 构建镜像
docker build -t feelu-ai .

# 运行容器
docker-compose up -d
```

## 性能优化

### 1. 模型优化
- 使用GPU加速（如果可用）
- 模型量化
- 模型剪枝

### 2. 系统优化
- 增加内存
- 使用SSD存储
- 优化网络连接

### 3. 代码优化
- 异步处理
- 缓存机制
- 批量处理

## 贡献指南

### 提交代码
1. Fork项目
2. 创建功能分支
3. 提交代码
4. 创建Pull Request

### 代码规范
- 使用Black格式化代码
- 遵循PEP 8规范
- 添加类型注解
- 编写文档字符串

## 许可证

本项目采用MIT许可证，详见LICENSE文件。

## 联系方式

- 项目主页：<repository-url>
- 问题反馈：<issues-url>
- 邮箱：<email>

## 更新日志

### v1.0.0 (2024-01-01)
- 初始版本发布
- 基础姿态检测功能
- 语音交互功能
- 健康数据管理

---

**注意**：这是一个开发中的项目，功能可能会不断更新和完善。建议定期查看项目更新。

