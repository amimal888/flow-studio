#!/bin/bash

echo "🚀 启动 Flow Studio 后端服务"
echo "================================"
echo ""

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 Python3"
    exit 1
fi

# 创建虚拟环境 (可选)
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
echo "⬇️ 安装依赖..."
pip install -q -r requirements.txt

echo ""
echo "✅ 准备完成！"
echo ""
echo "请选择要启动的服务:"
echo "  1) 图片生成服务 (端口 5001)"
echo "  2) 视频生成服务 (端口 5002)"
echo "  3) 同时启动两个服务"
echo ""
read -p "请输入选项 (1/2/3): " choice

case $choice in
    1)
        echo ""
        echo "🎨 启动图片生成服务..."
        echo "🔗 http://localhost:5001"
        python3 server.py
        ;;
    2)
        echo ""
        echo "🎬 启动视频生成服务..."
        echo "🔗 http://localhost:5002"
        python3 video_server.py
        ;;
    3)
        echo ""
        echo "🎨 启动图片生成服务 (端口 5001)..."
        python3 server.py &
        PID1=$!
        
        echo "🎬 启动视频生成服务 (端口 5002)..."
        python3 video_server.py &
        PID2=$!
        
        echo ""
        echo "✅ 两个服务已启动"
        echo "🔗 图片: http://localhost:5001"
        echo "🔗 视频: http://localhost:5002"
        echo ""
        echo "按 Ctrl+C 停止所有服务"
        
        # 等待并清理
        trap "kill $PID1 $PID2 2>/dev/null" EXIT
        wait
        ;;
    *)
        echo "❌ 无效选项"
        exit 1
        ;;
esac
