# Google Flow API 捕获工具使用指南

## 方法：使用 mitmproxy 抓包

由于需要使用本地浏览器（而非 Playwright），我们将使用 mitmproxy 作为代理来捕获 API 请求。

## 📦 安装步骤

### 1. 安装 mitmproxy

```bash
brew install mitmproxy
```

### 2. 启动代理服务器

```bash
cd /Users/lijing/Desktop/flow/flow_studio/tools
mitmproxy -s capture_addon.py --listen-port 8888
```

### 3. 配置浏览器代理

**方法 A: 使用 Chrome 命令行启动（推荐）**

打开新的终端窗口，运行：

```bash
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome \
  --proxy-server="localhost:8888" \
  --ignore-certificate-errors \
  --user-data-dir="/tmp/chrome_proxy_profile"
```

**方法 B: 手动配置系统代理**

1. 打开 系统设置 > 网络 > 高级 > 代理
2. 勾选 "网页代理(HTTP)" 和 "安全网页代理(HTTPS)"
3. 服务器地址: `localhost`，端口: `8888`
4. 点击"好"保存

### 4. 安装 mitmproxy 证书（首次使用）

1. 启动代理后，在浏览器访问: `http://mitm.it`
2. 下载并安装对应系统的证书
3. macOS: 双击证书 -> 添加到钥匙串 -> 在"钥匙串访问"中找到证书 -> 右键 -> 显示简介 -> 信任 -> 始终信任

### 5. 开始操作

1. 在浏览器中访问: `https://labs.google/fx/tools/flow`
2. 登录您的 Google 账号
3. 依次进行以下操作:
   - **文生图** (Text-to-Image)
   - **图生视频** (Image-to-Video)  
   - **多图生视频** (Multi-Image-to-Video)

### 6. 查看结果

所有捕获的 API 请求和响应会实时保存到:
```
/Users/lijing/Desktop/flow/flow_studio/tools/api_captures/api_capture_YYYYMMDD_HHMMSS.json
```

### 7. 完成后

- 在 mitmproxy 终端按 `q` 退出
- 如果使用了系统代理，记得关闭代理设置
- 如果使用命令行启动 Chrome，直接关闭浏览器即可

## 💡 提示

- mitmproxy 会在终端显示实时的请求日志
- 每次捕获到新的请求都会自动保存
- 捕获的数据包含完整的请求头、请求体和响应内容
