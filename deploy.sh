#!/bin/bash

# FeelU AI - 智能私人助理系统部署脚本
# 适用于地瓜机器人RDK S100

echo "开始部署FeelU AI智能私人助理系统..."

# 检查Python版本
python_version=$(python3 --version 2>&1 | grep -oP '\d+\.\d+')
if [[ $(echo "$python_version >= 3.9" | bc -l) -eq 0 ]]; then
    echo "错误: 需要Python 3.9或更高版本，当前版本: $python_version"
    exit 1
fi

# 创建虚拟环境
echo "创建Python虚拟环境..."
python3 -m venv feelu_env
source feelu_env/bin/activate

# 升级pip
pip install --upgrade pip

# 安装依赖
echo "安装Python依赖..."
pip install -r requirements.txt

# 创建必要的目录
echo "创建必要的目录..."
mkdir -p uploads
mkdir -p models
mkdir -p logs
mkdir -p static

# 设置环境变量
echo "设置环境变量..."
cat > .env << EOF
# 数据库配置
DATABASE_URL=sqlite:///./feelu_ai.db
REDIS_URL=redis://localhost:6379/0

# API配置
SECRET_KEY=$(openssl rand -hex 32)
DEBUG=False

# 机器人配置
ROBOT_CAMERA_INDEX=0
ROBOT_MIC_INDEX=0
ROBOT_CAPTURE_INTERVAL=10

# 健康监测配置
WATER_REMINDER_INTERVAL=60
POSTURE_CHECK_INTERVAL=30
SITTING_WARNING_TIME=60

# 第三方API配置（可选）
# OPENAI_API_KEY=your_openai_api_key
# AZURE_SPEECH_KEY=your_azure_speech_key
# AZURE_SPEECH_REGION=your_azure_region
EOF

# 创建systemd服务文件
echo "创建systemd服务文件..."
sudo tee /etc/systemd/system/feelu-ai.service > /dev/null << EOF
[Unit]
Description=FeelU AI Smart Assistant
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$(pwd)
Environment=PATH=$(pwd)/feelu_env/bin
ExecStart=$(pwd)/feelu_env/bin/python backend/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# 创建机器人服务文件
sudo tee /etc/systemd/system/feelu-robot.service > /dev/null << EOF
[Unit]
Description=FeelU AI Robot Controller
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$(pwd)
Environment=PATH=$(pwd)/feelu_env/bin
ExecStart=$(pwd)/feelu_env/bin/python robot/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# 重新加载systemd
sudo systemctl daemon-reload

# 启用服务
sudo systemctl enable feelu-ai.service
sudo systemctl enable feelu-robot.service

echo "部署完成！"
echo ""
echo "下一步操作："
echo "1. 配置数据库（SQLite和Redis）"
echo "2. 启动服务："
echo "   sudo systemctl start feelu-ai.service"
echo "   sudo systemctl start feelu-robot.service"
echo "3. 检查服务状态："
echo "   sudo systemctl status feelu-ai.service"
echo "   sudo systemctl status feelu-robot.service"
echo "4. 查看日志："
echo "   sudo journalctl -u feelu-ai.service -f"
echo "   sudo journalctl -u feelu-robot.service -f"
echo ""
echo "API文档地址: http://localhost:8000/docs"

