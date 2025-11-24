# 🎯 下一步操作指南

## 当前状态

✅ **本地代码**: 已准备完毕  
✅ **认证文件**: cookies.json 和 token.txt 已存在且有效  
✅ **Git 仓库**: 已初始化并提交  
✅ **部署脚本**: 已创建完成  
⏳ **等待**: 推送到 GitHub

---

## 🚀 两种部署方式

### 方式 A: 一键部署（最简单）⭐

```bash
cd /Users/lijing/Desktop/flow/flow_studio
./one_click_deploy.sh
```

按提示操作：
1. 输入 GitHub Token
2. 输入服务器 IP
3. 等待自动完成

**时间**: 约 5-10 分钟

---

### 方式 B: 手动部署（更灵活）

#### 1. 推送到 GitHub

```bash
cd /Users/lijing/Desktop/flow/flow_studio

# 创建 Token: https://github.com/settings/tokens/new
# 然后推送（替换 YOUR_TOKEN）
git push https://YOUR_TOKEN@github.com/amimal888/flow-studio.git main
```

#### 2. 在服务器部署

```bash
# SSH 连接服务器
ssh root@your_server_ip

# 下载并运行部署脚本
wget https://raw.githubusercontent.com/amimal888/flow-studio/main/deploy.sh
chmod +x deploy.sh
sudo bash deploy.sh
```

#### 3. 上传认证文件

```bash
# 在本地 Mac 运行
scp backend_package/cookies.json root@your_server_ip:/root/flow-studio/backend_package/
scp backend_package/token.txt root@your_server_ip:/root/flow-studio/backend_package/
```

#### 4. 启动服务

```bash
# 在服务器上运行
cd /root/flow-studio/backend_package
sudo systemctl start flow-image flow-video
sudo systemctl enable flow-image flow-video
```

---

## 📚 相关文档

所有文档都在 `/Users/lijing/Desktop/flow/flow_studio/` 目录：

| 文档 | 说明 |
| :--- | :--- |
| `README.md` | 项目介绍和使用说明 |
| `QUICK_DEPLOY.md` | 快速部署指南（推荐阅读）|
| `DEPLOYMENT_GUIDE.md` | 详细部署指南 |
| `GITHUB_PUSH_GUIDE.md` | GitHub 推送指南 |
| `PROJECT_SUMMARY.md` | 项目完整总结 |
| `backend_package/README.md` | API 接口文档 |
| `backend_package/AUTO_AUTH_GUIDE.md` | 认证系统使用指南 |

---

## 🎯 推荐流程

### 如果您是第一次部署

1. 阅读 `QUICK_DEPLOY.md`（5 分钟）
2. 运行 `./one_click_deploy.sh`
3. 测试 API 是否正常工作

### 如果您想了解更多细节

1. 阅读 `PROJECT_SUMMARY.md` 了解项目全貌
2. 阅读 `DEPLOYMENT_GUIDE.md` 了解部署细节
3. 阅读 `backend_package/README.md` 了解 API 使用

---

## 🧪 部署后测试

### 测试图片生成

```bash
curl -X POST http://your_server_ip:5001/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "a beautiful sunset over the ocean",
    "count": 1,
    "aspect": "16:9"
  }'
```

### 测试视频生成

```bash
curl -X POST http://your_server_ip:5002/video/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "waves crashing on the beach",
    "model": "veo_3.1_fast",
    "duration": "5s"
  }'
```

---

## 📊 服务管理

### 查看服务状态

```bash
ssh root@your_server_ip
sudo systemctl status flow-image flow-video
```

### 查看日志

```bash
# 图片服务日志
sudo journalctl -u flow-image -f

# 视频服务日志
sudo journalctl -u flow-video -f
```

### 重启服务

```bash
sudo systemctl restart flow-image flow-video
```

---

## ❓ 常见问题

### Q: GitHub Token 在哪里创建？

A: 访问 https://github.com/settings/tokens/new
   - Note: `flow-studio`
   - Expiration: `90 days`
   - 勾选: `repo` (所有权限)

### Q: 服务器配置要求？

A: 
- **最低**: 2核 4GB 40GB SSD
- **推荐**: 4核 8GB 100GB SSD
- **操作系统**: Ubuntu 22.04 LTS

### Q: 如何更新代码？

A: 
```bash
# 在服务器上
cd /root/flow-studio
git pull
sudo systemctl restart flow-image flow-video
```

### Q: 认证文件多久需要更新？

A: 建议每周更新一次，或设置 cron 任务自动更新

---

## 🎉 准备好了吗？

### 立即开始部署

```bash
cd /Users/lijing/Desktop/flow/flow_studio
./one_click_deploy.sh
```

### 或者先阅读文档

```bash
# 查看快速部署指南
open QUICK_DEPLOY.md

# 查看项目总结
open PROJECT_SUMMARY.md
```

---

**💡 提示**: 推荐使用 `one_click_deploy.sh` 一键部署，简单快速！

**📧 需要帮助？** 查看相关文档或在 GitHub 提交 Issue
