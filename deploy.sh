#!/bin/bash
# 服务器快速部署脚本

echo "🚀 Flow Studio 服务器部署脚本"
echo "================================"

# 检查是否为 root
if [ "$EUID" -ne 0 ]; then 
    echo "⚠️  请使用 root 权限运行: sudo bash deploy.sh"
    exit 1
fi

# 更新系统
echo ""
echo "📦 更新系统..."
apt update && apt upgrade -y

# 安装基础依赖
echo ""
echo "📦 安装基础依赖..."
apt install -y python3 python3-pip git curl

# 安装 Playwright 系统依赖
echo ""
echo "📦 安装 Playwright 依赖..."
apt install -y \
    libnss3 \
    libatk-bridge2.0-0 \
    libdrm2 \
    libxkbcommon0 \
    libgbm1 \
    libasound2 \
    libxrandr2 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libcups2 \
    libpango-1.0-0 \
    libcairo2 \
    libgdk-pixbuf2.0-0 \
    libgtk-3-0

# 克隆代码（如果还没有）
if [ ! -d "flow-studio" ]; then
    echo ""
    echo "📥 克隆代码..."
    read -p "请输入 GitHub 仓库地址: " REPO_URL
    git clone $REPO_URL flow-studio
fi

cd flow-studio/backend_package

# 安装 Python 依赖
echo ""
echo "📦 安装 Python 依赖..."
pip3 install -r requirements.txt
pip3 install playwright
playwright install chromium

# 配置认证
echo ""
echo "🔐 配置认证信息..."
echo "请选择认证方式:"
echo "  1) 自动提取（需要本地 Chrome 浏览器）"
echo "  2) 手动配置"
read -p "请选择 (1/2): " AUTH_CHOICE

if [ "$AUTH_CHOICE" = "1" ]; then
    python3 auto_refresh.py
else
    echo ""
    echo "请手动创建以下文件:"
    echo "  - cookies.json"
    echo "  - token.txt"
    echo ""
    read -p "完成后按回车继续..."
fi

# 创建 systemd 服务
echo ""
echo "📝 创建 systemd 服务..."

# 图片服务
cat > /etc/systemd/system/flow-image.service << EOF
[Unit]
Description=Flow Studio Image Generation Service
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=$(pwd)
ExecStart=/usr/bin/python3 server.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# 视频服务
cat > /etc/systemd/system/flow-video.service << EOF
[Unit]
Description=Flow Studio Video Generation Service
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=$(pwd)
ExecStart=/usr/bin/python3 video_server.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# 重载 systemd
systemctl daemon-reload

# 启动服务
echo ""
echo "🚀 启动服务..."
systemctl start flow-image
systemctl start flow-video

# 设置开机自启
systemctl enable flow-image
systemctl enable flow-video

# 检查状态
echo ""
echo "✅ 部署完成!"
echo ""
echo "📊 服务状态:"
systemctl status flow-image --no-pager -l
echo ""
systemctl status flow-video --no-pager -l

echo ""
echo "🔗 服务地址:"
echo "  图片生成: http://$(hostname -I | awk '{print $1}'):5001"
echo "  视频生成: http://$(hostname -I | awk '{print $1}'):5002"

echo ""
echo "📝 常用命令:"
echo "  查看日志: journalctl -u flow-image -f"
echo "  重启服务: systemctl restart flow-image"
echo "  停止服务: systemctl stop flow-image"
