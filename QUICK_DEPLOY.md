# 🚀 服务器部署快速指南

## 📋 准备清单

### 本地准备（已完成 ✅）

- ✅ 代码已提交到 Git
- ✅ 认证文件已准备好（cookies.json, token.txt）
- ✅ 部署脚本已创建（deploy.sh）
- ⏳ 等待推送到 GitHub

### 服务器要求

- **操作系统**: Ubuntu 22.04 LTS（推荐）
- **配置**: 最低 2核 4GB，推荐 4核 8GB
- **Python**: 3.8+
- **网络**: 需要能访问 Google API

---

## 🎯 部署步骤（5 分钟完成）

### 步骤 1: 推送代码到 GitHub

```bash
# 在本地 Mac 上运行
cd /Users/lijing/Desktop/flow/flow_studio

# 创建 GitHub Token: https://github.com/settings/tokens/new
# 然后推送（替换 YOUR_TOKEN）
git push https://YOUR_TOKEN@github.com/amimal888/flow-studio.git main
```

### 步骤 2: 连接服务器

```bash
ssh root@your_server_ip
```

### 步骤 3: 运行自动部署

```bash
# 下载部署脚本
wget https://raw.githubusercontent.com/amimal888/flow-studio/main/deploy.sh

# 运行部署
chmod +x deploy.sh
sudo bash deploy.sh
```

按提示操作：
1. 输入仓库地址: `https://github.com/amimal888/flow-studio.git`
2. 选择认证方式: 输入 `2`（手动配置）

### 步骤 4: 上传认证文件

在**本地 Mac** 新开一个终端窗口：

```bash
# 上传 cookies.json
scp /Users/lijing/Desktop/flow/flow_studio/backend_package/cookies.json \
    root@your_server_ip:/root/flow-studio/backend_package/

# 上传 token.txt
scp /Users/lijing/Desktop/flow/flow_studio/backend_package/token.txt \
    root@your_server_ip:/root/flow-studio/backend_package/
```

### 步骤 5: 启动服务

回到服务器终端：

```bash
cd /root/flow-studio/backend_package

# 启动服务
sudo systemctl start flow-image flow-video

# 设置开机自启
sudo systemctl enable flow-image flow-video

# 查看状态
sudo systemctl status flow-image
sudo systemctl status flow-video
```

---

## 🧪 测试服务

### 测试图片生成

```bash
curl -X POST http://localhost:5001/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "a beautiful cat", "count": 1}'
```

### 测试视频生成

```bash
curl -X POST http://localhost:5002/video/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "ocean waves", "model": "veo_3.1_fast"}'
```

---

## 📊 服务管理命令

```bash
# 查看日志
sudo journalctl -u flow-image -f
sudo journalctl -u flow-video -f

# 重启服务
sudo systemctl restart flow-image flow-video

# 停止服务
sudo systemctl stop flow-image flow-video

# 查看状态
sudo systemctl status flow-image flow-video
```

---

## 🔒 安全配置（可选但推荐）

### 1. 配置防火墙

```bash
# 安装 UFW
sudo apt install ufw

# 允许 SSH
sudo ufw allow 22

# 只允许特定 IP 访问服务
sudo ufw allow from YOUR_IP to any port 5001
sudo ufw allow from YOUR_IP to any port 5002

# 启用防火墙
sudo ufw enable
```

### 2. 设置定时刷新认证

```bash
# 编辑 crontab
crontab -e

# 添加以下行（每天凌晨 2 点刷新）
0 2 * * * cd /root/flow-studio/backend_package && python3 auto_refresh.py -y
```

---

## 🌐 外网访问配置

### 方式 1: 使用 Nginx 反向代理

```bash
# 安装 Nginx
sudo apt install nginx

# 创建配置文件
sudo nano /etc/nginx/sites-available/flow-studio

# 添加以下内容:
server {
    listen 80;
    server_name your_domain.com;

    location /api/image/ {
        proxy_pass http://localhost:5001/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /api/video/ {
        proxy_pass http://localhost:5002/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}

# 启用配置
sudo ln -s /etc/nginx/sites-available/flow-studio /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 方式 2: 直接开放端口

```bash
# 开放端口
sudo ufw allow 5001
sudo ufw allow 5002
```

然后访问:
- 图片: `http://your_server_ip:5001/generate`
- 视频: `http://your_server_ip:5002/video/generate`

---

## ❓ 常见问题

### Q: 服务启动失败？

```bash
# 查看详细日志
sudo journalctl -u flow-image -n 50 --no-pager
sudo journalctl -u flow-video -n 50 --no-pager
```

### Q: 认证失败？

```bash
# 检查认证文件
ls -la /root/flow-studio/backend_package/cookies.json
ls -la /root/flow-studio/backend_package/token.txt

# 重新上传认证文件
```

### Q: 如何更新代码？

```bash
cd /root/flow-studio
git pull
sudo systemctl restart flow-image flow-video
```

---

## 📈 性能优化

### 1. 增加并发处理

编辑 `server.py` 和 `video_server.py`，修改：

```python
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, threaded=True, processes=4)
```

### 2. 使用 Gunicorn（生产环境推荐）

```bash
# 安装 Gunicorn
pip3 install gunicorn

# 启动图片服务
gunicorn -w 4 -b 0.0.0.0:5001 server:app

# 启动视频服务
gunicorn -w 2 -b 0.0.0.0:5002 video_server:app
```

---

## 🎉 部署完成检查清单

- [ ] 代码已推送到 GitHub
- [ ] 服务器已运行 deploy.sh
- [ ] 认证文件已上传
- [ ] 服务已启动（systemctl status 显示 active）
- [ ] 图片生成 API 测试通过
- [ ] 视频生成 API 测试通过
- [ ] 防火墙已配置（可选）
- [ ] 定时任务已设置（可选）

---

**🎊 恭喜！部署完成！**

现在您可以通过 API 使用图片和视频生成服务了！
