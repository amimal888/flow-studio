# Flow Studio - Google Flow API 后端服务

完整的图片和视频生成后端服务，支持 Google Flow (Imagen 4 + Veo 3.1) API。

## ✨ 功能特性

- 🎨 **图片生成**: 文生图、图生图、多图融合
- 🎬 **视频生成**: 文生视频、图生视频、多图生视频
- 🔐 **自动认证**: 自动提取 Chrome Cookies 和 Token
- 🚀 **独立服务**: 图片(5001)和视频(5002)分离部署
- 📦 **开箱即用**: 一键启动脚本

## 🎯 支持的模型

### 图片模型
- **Imagen 4** (GEM_PIX_2)

### 视频模型
- **Veo 3.1 Fast** - 快速生成
- **Veo 3.1 Quality** - 高质量输出
- **Veo 2 Fast** - 快速原型
- **Veo 2 Quality** - 高质量

## 📦 快速开始

### 1. 克隆仓库

```bash
git clone https://github.com/YOUR_USERNAME/flow-studio.git
cd flow-studio/backend_package
```

### 2. 安装依赖

```bash
pip install -r requirements.txt

# 如果需要自动提取 Token（推荐）
pip install playwright
playwright install chromium
```

### 3. 配置认证

**方式 A: 自动提取（推荐）**

```bash
python3 auto_refresh.py
# 输入 y 确认
# Cookies 和 Token 将自动提取并保存
```

**方式 B: 手动配置**

1. 将 `cookies.json.example` 复制为 `cookies.json`
2. 将 `token.txt.example` 复制为 `token.txt`
3. 填入您的认证信息

### 4. 启动服务

```bash
./run.sh
# 选择 1: 只启动图片服务
# 选择 2: 只启动视频服务
# 选择 3: 同时启动两个服务（推荐）
```

## 📚 API 文档

### 图片生成 (端口 5001)

#### 文生图
```bash
curl -X POST http://localhost:5001/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "a beautiful cat",
    "count": 4,
    "aspect": "1:1"
  }'
```

#### 图生图
```bash
curl -X POST http://localhost:5001/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "make it anime style",
    "image": ["https://example.com/image.jpg"],
    "count": 1
  }'
```

### 视频生成 (端口 5002)

#### 文生视频
```bash
curl -X POST http://localhost:5002/video/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "ocean waves at sunset",
    "model": "veo_3.1_fast",
    "duration": "5s"
  }'
```

#### 图生视频
```bash
curl -X POST http://localhost:5002/video/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "camera pans slowly",
    "images": ["https://example.com/image.jpg"],
    "model": "veo_3.1_quality",
    "duration": "8s"
  }'
```

## 🔧 配置说明

### 环境变量

```bash
# 项目 ID（可选，默认使用内置 ID）
export PROJECT_ID="your-project-id"

# 输出目录（可选）
export OUTPUT_DIR="/path/to/outputs"
```

### 认证文件

- `cookies.json` - Google 账号 Cookies
- `token.txt` - Google API Token

**注意**: 这些文件包含敏感信息，已添加到 `.gitignore`

## 📖 详细文档

- [完整 API 文档](backend_package/README.md)
- [自动认证指南](backend_package/AUTO_AUTH_GUIDE.md)
- [实现报告](IMPLEMENTATION_REPORT.md)

## 🛠️ 开发

### 项目结构

```
flow_studio/
├── backend_package/          # 可独立部署的后端包
│   ├── server.py            # 图片生成服务器
│   ├── video_server.py      # 视频生成服务器
│   ├── generator.py         # 图片生成核心
│   ├── video_generator.py   # 视频生成核心
│   ├── auth_manager.py      # 认证管理器
│   ├── auto_auth.py         # 自动认证提取
│   ├── auto_refresh.py      # 统一刷新工具
│   ├── extract_token_playwright.py  # Playwright Token 提取
│   ├── requirements.txt     # Python 依赖
│   └── run.sh              # 启动脚本
├── core/                    # 核心模块（开发用）
├── tools/                   # 工具脚本
└── outputs/                 # 生成文件输出目录
```

### 测试

```bash
# 测试图片生成
python3 backend_package/test_api.py

# 测试视频生成
python3 backend_package/test_video_api.py
```

## 🚀 部署到服务器

### 1. 服务器要求

- **操作系统**: Ubuntu 22.04 LTS（推荐）
- **配置**: 4核 8GB 100GB SSD（最低 2核 4GB）
- **Python**: 3.8+

### 2. 部署步骤

```bash
# 在服务器上
git clone https://github.com/YOUR_USERNAME/flow-studio.git
cd flow-studio/backend_package

# 安装依赖
pip3 install -r requirements.txt
pip3 install playwright
playwright install chromium
playwright install-deps

# 配置认证
python3 auto_refresh.py

# 启动服务（后台运行）
nohup python3 server.py > image_server.log 2>&1 &
nohup python3 video_server.py > video_server.log 2>&1 &
```

### 3. 使用 systemd（推荐）

创建服务文件 `/etc/systemd/system/flow-image.service`:

```ini
[Unit]
Description=Flow Studio Image Generation Service
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/flow-studio/backend_package
ExecStart=/usr/bin/python3 server.py
Restart=always

[Install]
WantedBy=multi-user.target
```

启动服务:
```bash
systemctl daemon-reload
systemctl start flow-image
systemctl enable flow-image
```

## ⚠️ 注意事项

1. **认证信息**: `cookies.json` 和 `token.txt` 会过期，建议设置定时任务自动刷新
2. **速率限制**: Google API 有速率限制，请控制并发请求
3. **安全性**: 不要将认证文件上传到 GitHub
4. **视频生成**: 通常需要 30-120 秒，请耐心等待

## 🔄 定时刷新认证

```bash
# 添加到 crontab
crontab -e

# 每小时自动刷新
0 * * * * cd /path/to/flow-studio/backend_package && python3 auto_refresh.py -y
```

## 📝 License

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📧 联系

如有问题，请提交 Issue。
