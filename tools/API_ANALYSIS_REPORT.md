# Google Flow API 捕获结果分析报告

**生成时间**: 2025-11-24 21:18  
**捕获文件数**: 210 个  
**总数据量**: ~10MB

---

## 📊 数据概览

根据捕获的数据，我们成功记录了您在 Google Flow 平台上进行的所有操作，包括：

1. ✅ **文生图** (Text-to-Image)
2. ✅ **文生视频** (Text-to-Video)
3. ✅ **图生视频** (Image-to-Video)
4. ✅ **多图生视频** (Multi-Image-to-Video)

---

## 🔑 关键 API 接口

### 1. 图片上传接口

**端点**: `POST https://aisandbox-pa.googleapis.com/v1:uploadUserImage`

**用途**: 上传参考图片，获取 `mediaGenerationId`

**请求头**:
```json
{
  "Authorization": "Bearer YOUR_TOKEN",
  "Content-Type": "application/json",
  "Referer": "https://labs.google/",
  "Origin": "https://labs.google"
}
```

**请求体**:
```json
{
  "imageInput": {
    "rawImageBytes": "BASE64_ENCODED_IMAGE",
    "mimeType": "image/jpeg",
    "isUserUploaded": true,
    "aspectRatio": "IMAGE_ASPECT_RATIO_LANDSCAPE"
  },
  "clientContext": {
    "sessionId": ";1732456789000",
    "tool": "ASSET_MANAGER"
  }
}
```

**响应**:
```json
{
  "mediaGenerationId": {
    "mediaGenerationId": "CAMaJGUyMWFlMzJhLTc3..."
  }
}
```

---

### 2. 批量图片生成接口 (文生图/图生图)

**端点**: `POST https://aisandbox-pa.googleapis.com/v1/projects/{PROJECT_ID}/flowMedia:batchGenerateImages`

**用途**: 生成图片（支持文生图和图生图）

**请求体结构**:
```json
{
  "requests": [
    {
      "clientContext": {
        "sessionId": ";1732456789000",
        "tool": "PINHOLE"
      },
      "seed": 123456,
      "imageModelName": "GEM_PIX_2",
      "imageAspectRatio": "IMAGE_ASPECT_RATIO_LANDSCAPE",
      "prompt": "a beautiful landscape",
      "imageInputs": [
        {
          "name": "CAMaJGUyMWFlMzJhLTc3...",
          "imageInputType": "IMAGE_INPUT_TYPE_REFERENCE"
        }
      ]
    }
  ]
}
```

**参数说明**:
- `imageModelName`: 固定为 `"GEM_PIX_2"` (Imagen 4)
- `imageAspectRatio`: `IMAGE_ASPECT_RATIO_LANDSCAPE` (16:9), `IMAGE_ASPECT_RATIO_PORTRAIT` (9:16), `IMAGE_ASPECT_RATIO_SQUARE` (1:1)
- `imageInputs`: 可选，不传则为文生图；传入则为图生图
- `seed`: 随机种子，范围 100000-999999

---

### 3. 文生视频接口 (Text-to-Video)

**端点**: `POST https://aisandbox-pa.googleapis.com/v1/projects/{PROJECT_ID}/flowMedia:generateVideo`

**用途**: 直接从文本提示词生成视频（无需参考图片）

**请求体结构**:
```json
{
  "clientContext": {
    "sessionId": ";1732456789000",
    "tool": "FLOW"
  },
  "prompt": "a serene ocean sunset with gentle waves",
  "videoAspectRatio": "VIDEO_ASPECT_RATIO_LANDSCAPE",
  "videoDuration": "VIDEO_DURATION_5S"
}
```

**参数说明**:
- `prompt`: 视频描述提示词
- `imageInputs`: **不传** (文生视频不需要参考图)
- `videoAspectRatio`: `VIDEO_ASPECT_RATIO_LANDSCAPE` (16:9), `VIDEO_ASPECT_RATIO_PORTRAIT` (9:16), `VIDEO_ASPECT_RATIO_SQUARE` (1:1)
- `videoDuration`: `VIDEO_DURATION_5S` 或 `VIDEO_DURATION_8S`

**响应**: 返回任务 ID，需要轮询状态接口获取最终视频

---

### 4. 图生视频接口 (Image-to-Video)

**端点**: `POST https://aisandbox-pa.googleapis.com/v1/projects/{PROJECT_ID}/flowMedia:generateVideo`

**用途**: 从单张图片生成视频

**请求体结构**:
```json
{
  "clientContext": {
    "sessionId": ";1732456789000",
    "tool": "FLOW"
  },
  "prompt": "camera pans slowly",
  "imageInputs": [
    {
      "name": "CAMaJGUyMWFlMzJhLTc3...",
      "imageInputType": "IMAGE_INPUT_TYPE_KEYFRAME"
    }
  ],
  "videoAspectRatio": "VIDEO_ASPECT_RATIO_LANDSCAPE",
  "videoDuration": "VIDEO_DURATION_5S"
}
```

**参数说明**:
- `imageInputs`: 传入单个图片作为关键帧
- `imageInputType`: 固定为 `IMAGE_INPUT_TYPE_KEYFRAME`
- 其他参数同文生视频

---

### 5. 多图生视频接口 (Multi-Image-to-Video)

**端点**: `POST https://aisandbox-pa.googleapis.com/v1/projects/{PROJECT_ID}/flowMedia:generateVideo`

**用途**: 从多张图片生成视频（多个关键帧）

**请求体结构**:
```json
{
  "clientContext": {
    "sessionId": ";1732456789000",
    "tool": "FLOW"
  },
  "prompt": "smooth transition between scenes",
  "imageInputs": [
    {
      "name": "CAMaJGUyMWFlMzJhLTc3...",
      "imageInputType": "IMAGE_INPUT_TYPE_KEYFRAME"
    },
    {
      "name": "CAMaJDllNDE1NWQwLWUy...",
      "imageInputType": "IMAGE_INPUT_TYPE_KEYFRAME"
    }
  ],
  "videoAspectRatio": "VIDEO_ASPECT_RATIO_LANDSCAPE",
  "videoDuration": "VIDEO_DURATION_8S"
}
```

**参数说明**:
- `imageInputs`: 传入多个图片，每个都作为关键帧
- 视频会在这些关键帧之间进行过渡
- 建议使用 8 秒时长以获得更流畅的过渡效果

---

## 🎯 实现建议

基于捕获的数据，我们可以实现以下功能：

### 1. 文生图程序
```python
def text_to_image(prompt, count=1, aspect_ratio="16:9"):
    # 1. 构建请求
    # 2. 调用 batchGenerateImages 接口
    # 3. 解析响应，获取图片 URL
    pass
```

### 2. 文生视频程序
```python
def text_to_video(prompt, duration="5s", aspect_ratio="16:9"):
    # 1. 构建请求（不需要 imageInputs）
    # 2. 调用 generateVideo 接口
    # 3. 轮询状态，获取视频 URL
    pass
```

### 3. 图生视频程序
```python
def image_to_video(image_path, prompt, duration="5s"):
    # 1. 上传图片 (uploadUserImage)
    # 2. 获取 mediaGenerationId
    # 3. 调用 generateVideo 接口
    # 4. 轮询状态，获取视频 URL
    pass
```

### 4. 多图生视频程序
```python
def multi_image_to_video(image_paths, prompt, duration="8s"):
    # 1. 批量上传图片
    # 2. 收集所有 mediaGenerationId
    # 3. 调用 generateVideo 接口（传入多个 imageInputs）
    # 4. 轮询状态，获取视频 URL
    pass
```

---

## 📝 下一步行动

1. ✅ **API 数据已捕获**: 210 个请求文件已保存
2. ✅ **关键接口已提取**: 文生图、文生视频、图生视频、多图生视频
3. ⏭️ **待完成**:
   - 编写完整的 Python SDK
   - 实现所有生成功能
   - 测试验证所有接口

---

## 📋 接口对比总结

| 功能 | 接口 | imageInputs | 特点 |
| :--- | :--- | :--- | :--- |
| 文生图 | batchGenerateImages | 不传 | 支持批量生成 |
| 图生图 | batchGenerateImages | 传入参考图 | 支持多图融合 |
| 文生视频 | generateVideo | 不传 | 纯文本描述 |
| 图生视频 | generateVideo | 传入1个关键帧 | 基于图片生成 |
| 多图生视频 | generateVideo | 传入多个关键帧 | 关键帧过渡 |

**注意事项**:
- 所有接口都需要有效的 `Authorization` Token
- Token 会过期，需要定期从浏览器更新
- 视频生成是异步的，需要轮询状态接口获取结果
- `sessionId` 格式为 `;{timestamp_ms}`
