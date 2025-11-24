# 🔐 自动认证功能说明

## 功能概述

为了避免每次都手动更新 `cookies.json` 和 `token.txt`，我已经添加了自动认证管理功能。

## 📦 新增文件

1. **`auto_auth.py`** - 自动提取 Chrome 浏览器的 Google Cookies
2. **`auth_manager.py`** - 认证管理器，自动检测和刷新认证信息

## 🚀 使用方法

### 方式 1: 自动提取 Cookies (推荐)

```bash
# 在 backend_package 目录下运行
python3 auto_auth.py
```

这个脚本会：
1. 自动从 Chrome 浏览器提取 Google Cookies
2. 保存到 `cookies.json`
3. 提示您手动更新 Token

**注意**: 运行前请关闭 Chrome 浏览器

### 方式 2: 集成到服务器 (自动)

服务器已经集成了自动认证检测：

```python
from auth_manager import get_auth_data, auto_refresh_if_needed

# 在每次生成前自动检查
if not auto_refresh_if_needed():
    return {"error": "Authentication failed"}

# 获取认证数据
token, cookies = get_auth_data()
```

## 🔄 工作流程

### Cookies (可自动提取)

1. 脚本自动从 Chrome 数据库读取 Google Cookies
2. 提取关键的认证 Cookies:
   - `__Secure-1PSID`
   - `__Secure-3PSID`
   - `SAPISID`
   - `APISID`
   - `SSID`
   - `SID`
   - `HSID`
3. 保存到 `cookies.json`

### Token (需手动更新)

由于 Token 存储在内存中，无法自动提取，需要手动操作：

1. 打开 Chrome 浏览器
2. 访问 `https://labs.google/fx/tools/flow`
3. 打开开发者工具 (F12)
4. 切换到 **Network** 标签
5. 刷新页面，找到任意 API 请求 (如 `batchGenerateImages`)
6. 查看请求头中的 `Authorization: Bearer ...`
7. 复制 `Bearer` 后面的完整 Token
8. 保存到 `token.txt`

## 📋 认证状态检查

```bash
# 检查当前认证状态
python3 -c "from auth_manager import check_auth_status; print(check_auth_status())"
```

输出示例:
```json
{
  "token": true,
  "cookies": true,
  "valid": true
}
```

## ⚙️ 配置选项

### 缓存时间

在 `auth_manager.py` 中可以调整缓存时间：

```python
CACHE_TTL = 300  # 5 分钟（秒）
```

### 自动刷新

服务器会在以下情况自动尝试刷新：
- 启动时检测到认证无效
- 每次生成请求前检查缓存
- API 返回 401/403 错误时

## 🛠️ 故障排除

### 问题 1: Cookies 提取失败

**原因**: Chrome 数据库被锁定

**解决**:
1. 完全关闭 Chrome 浏览器
2. 重新运行 `python3 auto_auth.py`

### 问题 2: Token 无效

**症状**: API 返回 401 或 403 错误

**解决**:
1. 手动更新 `token.txt`
2. 确保 Token 完整（通常很长，100+ 字符）
3. 不要包含 `Bearer ` 前缀

### 问题 3: 认证频繁过期

**原因**: Google 会定期刷新认证信息

**解决**:
1. 设置定时任务，每小时运行一次 `auto_auth.py`
2. 或在每次使用前手动运行一次

## 📝 最佳实践

### 开发环境

```bash
# 每天开始工作前运行一次
python3 auto_auth.py

# 然后启动服务器
./run.sh
```

### 生产环境

1. 使用专用的 Google 账号
2. 设置 cron 任务自动刷新 Cookies:
   ```bash
   # 每小时刷新一次
   0 * * * * cd /path/to/backend_package && python3 auto_auth.py
   ```
3. 监控认证状态，失败时发送告警

## 🔒 安全建议

1. **不要提交认证文件到 Git**:
   ```bash
   # .gitignore
   cookies.json
   token.txt
   auth_token.txt
   ```

2. **限制文件权限**:
   ```bash
   chmod 600 cookies.json token.txt
   ```

3. **使用环境变量** (可选):
   ```bash
   export GOOGLE_TOKEN="your_token_here"
   ```

## 📊 认证流程图

```
用户请求
  ↓
检查缓存 (5分钟有效期)
  ↓
缓存有效? → 是 → 使用缓存
  ↓ 否
从文件加载
  ↓
文件存在? → 是 → 加载并缓存
  ↓ 否
自动提取 (仅 Cookies)
  ↓
提取成功? → 是 → 保存并缓存
  ↓ 否
返回错误 + 提示手动更新
```

## ✅ 总结

- ✅ **Cookies**: 可以自动从 Chrome 提取
- ⚠️ **Token**: 需要手动从浏览器复制
- 🔄 **自动刷新**: 每 5 分钟检查一次
- 💾 **缓存机制**: 减少文件读取次数
- 🛡️ **错误处理**: 自动降级到手动模式
