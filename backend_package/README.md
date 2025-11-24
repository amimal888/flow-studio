# Flow Studio Backend Package

这是一个独立的后端包，包含运行 Flow Studio 图片和视频生成服务所需的所有文件。您可以将其部署在任何安装了 Python 3 的机器上。

## 📦 目录结构

- `server.py`: 图片生成服务器 (端口 5001)
- `video_server.py`: 视频生成服务器 (端口 5002)
- `generator.py`: 图片生成核心逻辑
- `video_generator.py`: 视频生成核心逻辑
- `requirements.txt`: Python 依赖列表
- `run.sh`: 一键启动脚本
- `cookies.json`: Google 账号认证 Cookie (需要定期更新)
- `token.txt` / `auth_token.txt`: 认证 Token (需要定期更新)

## 🚀 快速开始

### 1. 环境准备

确保您的系统已安装 **Python 3.8+**。

### 2. 启动服务

**方式 A: 使用启动脚本（推荐）**

```bash
./run.sh
```

然后选择:
- 选项 1: 只启动图片生成服务
- 选项 2: 只启动视频生成服务  
- 选项 3: 同时启动两个服务

**方式 B: 手动启动**

```bash
# 安装依赖
pip install -r requirements.txt

# 启动图片生成服务
python3 server.py

# 或启动视频生成服务
python3 video_server.py

# 或同时启动（两个终端）
python3 server.py &
python3 video_server.py
```

---

## 📚 API 接口文档

### 图片生成服务 (端口 5001)

#### 1. 文生图 / 图生图

**端点**: `POST http://localhost:5001/generate`

```json
{
  "prompt": "a beautiful landscape",
  "image": ["url1", "url2"],  // 可选，不传则为文生图
  "count": 4,
  "aspect": "16:9"  // 16:9, 9:16, 1:1
}
```

#### 2. 批量任务队列

**端点**: `POST http://localhost:5001/api/batch`

```json
{
  "tasks": [
    {
      "prompt": "cat",
      "image": "url",  // 可选
      "count": 1,
      "ratio": "1:1"
    }
  ]
}
```

---

### 视频生成服务 (端口 5002)

#### 1. 生成视频 (文生视频/图生视频/多图生视频)

**端点**: `POST http://localhost:5002/video/generate`

```json
{
  "prompt": "a serene ocean sunset",
  "images": ["image_url1", "image_url2"],  // 可选，不传则为文生视频
  "model": "veo_3.1_fast",  // veo_3.1_fast, veo_3.1_quality, veo_2_fast, veo_2_quality
  "duration": "5s",  // 5s, 8s
  "aspect_ratio": "16:9"  // 16:9, 9:16, 1:1
}
```

**响应**:
```json
{
  "task_id": "projects/.../operations/...",
  "status": "processing"
}
```

#### 2. 查询视频状态

**端点**: `GET http://localhost:5002/video/status/<task_id>`

**响应**:
```json
{
  "status": "completed",  // processing, completed, failed
  "video_url": "https://storage.googleapis.com/..."
}
```

#### 3. 等待视频完成（阻塞式）

**端点**: `GET http://localhost:5002/video/wait/<task_id>?max_wait=300`

自动等待视频生成完成，最多等待 300 秒。

#### 4. 列出所有任务

**端点**: `GET http://localhost:5002/video/tasks`

---

## 🎯 使用示例

### Python 示例

```python
import requests

# 文生图
response = requests.post('http://localhost:5001/generate', json={
    'prompt': 'a cat',
    'count': 1
})
print(response.json())

# 文生视频
response = requests.post('http://localhost:5002/video/generate', json={
    'prompt': 'ocean waves',
    'model': 'veo_3.1_fast',
    'duration': '5s'
})
task_id = response.json()['task_id']

# 等待视频完成
response = requests.get(f'http://localhost:5002/video/wait/{task_id}')
print(response.json()['video_url'])
```

### cURL 示例

```bash
# 文生图
curl -X POST http://localhost:5001/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "a cat", "count": 1}'

# 文生视频
curl -X POST http://localhost:5002/video/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "ocean waves", "model": "veo_3.1_fast"}'
```

---

## 🎬 视频模型说明

| 模型 | 速度 | 质量 | 推荐用途 |
| :--- | :--- | :--- | :--- |
| `veo_3.1_fast` | ⚡ 快 | ⭐⭐⭐ | 快速预览、测试 |
| `veo_3.1_quality` | 🐢 慢 | ⭐⭐⭐⭐⭐ | 最终输出、高质量需求 |
| `veo_2_fast` | ⚡ 快 | ⭐⭐ | 快速原型 |
| `veo_2_quality` | 🐢 慢 | ⭐⭐⭐⭐ | 高质量输出 |

---

## ⚠️ 维护说明

### Token 与 Cookie 更新

Google 的认证信息会过期。如果遇到 `401` 或生成失败，请更新以下文件：

1.  **cookies.json**: 从浏览器导出 Google 账号的 cookies
2.  **token.txt**: 从浏览器开发者工具的网络请求头中获取 `Authorization: Bearer ...` 后的 token

### 常见问题

-   **生成失败 (Error: No tokens available)**: 检查 `token.txt` 是否为空或过期
-   **图片无法访问**: 优先使用返回的 `url` (Google 直链)
-   **视频生成超时**: 视频生成通常需要 30-120 秒，请耐心等待
-   **端口冲突**: 如果端口被占用，可以修改 `server.py` 和 `video_server.py` 中的端口号

### 性能优化

-   **并发处理**: 图片和视频服务运行在不同端口，可以同时处理请求，互不影响
-   **异步视频生成**: 视频生成是异步的，提交任务后可以继续处理其他请求
-   **批量图片生成**: 使用 `/api/batch` 接口可以批量处理大量图片生成任务
