#!/bin/bash
# Flow Studio 一键部署助手

echo "🚀 Flow Studio 一键部署助手"
echo "================================"
echo ""

# 检查是否在正确的目录
if [ ! -f "README.md" ]; then
    echo "❌ 错误: 请在 flow_studio 目录下运行此脚本"
    exit 1
fi

# 步骤 1: 推送到 GitHub
echo "📤 步骤 1/4: 推送代码到 GitHub"
echo "================================"
echo ""
echo "请访问: https://github.com/settings/tokens/new"
echo "创建一个 Personal Access Token (勾选 repo 权限)"
echo ""
read -p "请输入您的 GitHub Token: " GITHUB_TOKEN

if [ -z "$GITHUB_TOKEN" ]; then
    echo "❌ Token 不能为空"
    exit 1
fi

echo ""
echo "正在推送到 GitHub..."
git push https://${GITHUB_TOKEN}@github.com/amimal888/flow-studio.git main

if [ $? -eq 0 ]; then
    echo "✅ 代码已成功推送到 GitHub"
else
    echo "❌ 推送失败，请检查 Token 是否正确"
    exit 1
fi

# 步骤 2: 连接服务器
echo ""
echo "🖥️  步骤 2/4: 连接服务器"
echo "================================"
echo ""
read -p "请输入服务器 IP 地址: " SERVER_IP

if [ -z "$SERVER_IP" ]; then
    echo "❌ 服务器 IP 不能为空"
    exit 1
fi

# 步骤 3: 部署代码
echo ""
echo "📦 步骤 3/4: 部署代码到服务器"
echo "================================"
echo ""
echo "正在连接服务器并部署..."

ssh root@${SERVER_IP} << 'ENDSSH'
# 下载部署脚本
wget -q https://raw.githubusercontent.com/amimal888/flow-studio/main/deploy.sh -O /tmp/deploy.sh

# 运行部署
chmod +x /tmp/deploy.sh
cd /tmp

# 自动化部署（非交互模式）
export DEBIAN_FRONTEND=noninteractive
bash deploy.sh <<EOF
https://github.com/amimal888/flow-studio.git
2
EOF

ENDSSH

if [ $? -eq 0 ]; then
    echo "✅ 代码已部署到服务器"
else
    echo "❌ 部署失败"
    exit 1
fi

# 步骤 4: 上传认证文件
echo ""
echo "🔐 步骤 4/4: 上传认证文件"
echo "================================"
echo ""

# 检查认证文件
if [ ! -f "backend_package/cookies.json" ]; then
    echo "⚠️  未找到 cookies.json，正在提取..."
    cd backend_package
    python3 auto_refresh.py -y
    cd ..
fi

if [ -f "backend_package/cookies.json" ] && [ -f "backend_package/token.txt" ]; then
    echo "正在上传认证文件..."
    scp backend_package/cookies.json root@${SERVER_IP}:/root/flow-studio/backend_package/
    scp backend_package/token.txt root@${SERVER_IP}:/root/flow-studio/backend_package/
    
    if [ $? -eq 0 ]; then
        echo "✅ 认证文件已上传"
    else
        echo "❌ 认证文件上传失败"
        exit 1
    fi
else
    echo "❌ 认证文件不存在，请先运行 auto_refresh.py"
    exit 1
fi

# 启动服务
echo ""
echo "🚀 启动服务..."
ssh root@${SERVER_IP} << 'ENDSSH'
cd /root/flow-studio/backend_package
systemctl start flow-image flow-video
systemctl enable flow-image flow-video
ENDSSH

# 完成
echo ""
echo "================================"
echo "🎉 部署完成！"
echo "================================"
echo ""
echo "📊 服务状态:"
echo "  图片生成: http://${SERVER_IP}:5001"
echo "  视频生成: http://${SERVER_IP}:5002"
echo ""
echo "🧪 测试命令:"
echo "  curl -X POST http://${SERVER_IP}:5001/generate \\"
echo "    -H 'Content-Type: application/json' \\"
echo "    -d '{\"prompt\": \"a cat\", \"count\": 1}'"
echo ""
echo "📝 查看日志:"
echo "  ssh root@${SERVER_IP} 'journalctl -u flow-image -f'"
echo ""
