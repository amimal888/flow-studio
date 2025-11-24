#!/bin/bash
# 快速上传到 GitHub 脚本

echo "📤 Flow Studio GitHub 上传工具"
echo "================================"

# 检查是否在正确的目录
if [ ! -f "README.md" ]; then
    echo "❌ 错误: 请在 flow_studio 目录下运行此脚本"
    exit 1
fi

# 检查 Git 是否已初始化
if [ ! -d ".git" ]; then
    echo "📝 初始化 Git 仓库..."
    git init
    git branch -M main
fi

# 添加所有文件
echo "📦 添加文件..."
git add .

# 提交
echo "💾 提交更改..."
read -p "请输入提交信息 (直接回车使用默认): " COMMIT_MSG
if [ -z "$COMMIT_MSG" ]; then
    COMMIT_MSG="Update: $(date '+%Y-%m-%d %H:%M:%S')"
fi
git commit -m "$COMMIT_MSG"

# 检查是否已添加远程仓库
if ! git remote | grep -q "origin"; then
    echo ""
    echo "🔗 添加远程仓库..."
    echo "请输入您的 GitHub 仓库地址"
    echo "格式: https://github.com/YOUR_USERNAME/flow-studio.git"
    read -p "仓库地址: " REPO_URL
    git remote add origin $REPO_URL
fi

# 推送到 GitHub
echo ""
echo "🚀 推送到 GitHub..."
git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ 上传成功!"
    echo ""
    echo "📋 下一步:"
    echo "1. 访问您的 GitHub 仓库查看代码"
    echo "2. 在服务器上运行:"
    echo "   git clone YOUR_REPO_URL"
    echo "   cd flow-studio"
    echo "   sudo bash deploy.sh"
else
    echo ""
    echo "❌ 上传失败"
    echo "💡 可能的原因:"
    echo "   - 仓库地址错误"
    echo "   - 没有权限"
    echo "   - 需要先在 GitHub 创建仓库"
fi
