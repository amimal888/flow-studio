# 📤 GitHub 上传和服务器部署指南

## 第一步：上传到 GitHub

### 1. 初始化 Git 仓库

```bash
cd /Users/lijing/Desktop/flow/flow_studio

# 初始化 Git
git init

# 添加所有文件
git add .

# 提交
git commit -m "Initial commit: Flow Studio backend"
```

### 2. 创建 GitHub 仓库

1. 访问 https://github.com/new
2. 仓库名称：`flow-studio`（或您喜欢的名字）
3. 描述：`Google Flow API Backend - Image & Video Generation`
4. 选择 **Private**（推荐，因为包含 API 调用逻辑）
5. **不要**勾选 "Add a README file"
6. 点击 "Create repository"

### 3. 推送到 GitHub

```bash
# 添加远程仓库（替换 YOUR_USERNAME）
git remote add origin https://github.com/YOUR_USERNAME/flow-studio.git

# 推送代码
git branch -M main
git push -u origin main
```

### 4. 验证上传

访问 `https://github.com/YOUR_USERNAME/flow-studio` 确认文件已上传

---

## 第二步：在服务器部署

### 方式 A：自动部署（推荐）

```bash
# 1. 连接服务器
ssh root@your_server_ip

# 2. 下载部署脚本
wget https://raw.githubusercontent.com/YOUR_USERNAME/flow-studio/main/deploy.sh

# 3. 运行部署脚本
chmod +x deploy.sh
sudo bash deploy.sh

# 4. 按提示输入 GitHub 仓库地址
# https://github.com/YOUR_USERNAME/flow-studio.git

# 5. 选择认证方式（推荐选 2 手动配置）
```

### 方式 B：手动部署

```bash
# 1. 连接服务器
ssh root@your_server_ip

# 2. 克隆代码
git clone https://github.com/YOUR_USERNAME/flow-studio.git
cd flow-studio/backend_package

# 3. 安装依赖
apt update
apt install -y python3 python3-pip
pip3 install -r requirements.txt

# 4. 配置认证
# 从本地上传 cookies.json 和 token.txt
# 或在服务器上运行 auto_refresh.py

# 5. 启动服务
./run.sh
```

---

## 第三步：配置认证信息

### 在本地提取认证

```bash
# 在本地 Mac 上运行
cd /Users/lijing/Desktop/flow/flow_studio/backend_package
python3 auto_refresh.py

# 会生成:
# - cookies.json
# - token.txt
```

### 上传到服务器

```bash
# 从本地上传到服务器
scp cookies.json root@your_server_ip:/root/flow-studio/backend_package/
scp token.txt root@your_server_ip:/root/flow-studio/backend_package/
```

---

## 第四步：启动服务

### 使用 systemd（推荐）

```bash
# 在服务器上
cd /root/flow-studio/backend_package

# 创建图片服务
sudo tee /etc/systemd/system/flow-image.service > /dev/null <<EOF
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
EOF

# 创建视频服务
sudo tee /etc/systemd/system/flow-video.service > /dev/null <<EOF
[Unit]
Description=Flow Studio Video Generation Service
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/flow-studio/backend_package
ExecStart=/usr/bin/python3 video_server.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# 启动服务
sudo systemctl daemon-reload
sudo systemctl start flow-image flow-video
sudo systemctl enable flow-image flow-video

# 查看状态
sudo systemctl status flow-image
sudo systemctl status flow-video
```

### 使用 nohup（简单方式）

```bash
# 后台运行
nohup python3 server.py > image.log 2>&1 &
nohup python3 video_server.py > video.log 2>&1 &

# 查看日志
tail -f image.log
tail -f video.log
```

---

## 第五步：测试服务

```bash
# 测试图片生成
curl -X POST http://your_server_ip:5001/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "a cat", "count": 1}'

# 测试视频生成
curl -X POST http://your_server_ip:5002/video/generate \
  -H "Content-Type: application/json" \
  -d '{"prompt": "ocean waves", "model": "veo_3.1_fast"}'
```

---

## 常见问题

### Q: 如何更新代码？

```bash
# 在服务器上
cd /root/flow-studio
git pull

# 重启服务
sudo systemctl restart flow-image flow-video
```

### Q: 如何查看日志？

```bash
# systemd 方式
sudo journalctl -u flow-image -f
sudo journalctl -u flow-video -f

# nohup 方式
tail -f image.log
tail -f video.log
```

### Q: 如何更新认证信息？

```bash
# 方式 1: 在本地提取后上传
scp cookies.json token.txt root@your_server_ip:/root/flow-studio/backend_package/

# 方式 2: 在服务器上运行（需要 Chrome）
cd /root/flow-studio/backend_package
python3 auto_refresh.py
```

### Q: 端口被占用怎么办？

```bash
# 查看占用端口的进程
sudo lsof -i :5001
sudo lsof -i :5002

# 杀死进程
sudo kill -9 PID

# 或修改 server.py 和 video_server.py 中的端口号
```

---

## 安全建议

1. **使用防火墙**
```bash
# 只允许特定 IP 访问
sudo ufw allow from YOUR_IP to any port 5001
sudo ufw allow from YOUR_IP to any port 5002
sudo ufw enable
```

2. **定期更新认证**
```bash
# 添加到 crontab
crontab -e

# 每天凌晨 2 点更新
0 2 * * * cd /root/flow-studio/backend_package && python3 auto_refresh.py -y
```

3. **备份重要文件**
```bash
# 备份认证文件
cp cookies.json cookies.json.backup
cp token.txt token.txt.backup
```

---

## 完整流程总结

```bash
# === 本地操作 ===
cd /Users/lijing/Desktop/flow/flow_studio
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/flow-studio.git
git push -u origin main

# 提取认证
cd backend_package
python3 auto_refresh.py

# === 服务器操作 ===
ssh root@your_server_ip
git clone https://github.com/YOUR_USERNAME/flow-studio.git
cd flow-studio

# 运行自动部署
sudo bash deploy.sh

# 或手动部署
cd backend_package
pip3 install -r requirements.txt
# 上传 cookies.json 和 token.txt
./run.sh
```

完成！🎉
