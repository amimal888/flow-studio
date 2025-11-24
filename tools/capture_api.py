#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API 捕获脚本 - 用于监控 Google Flow 的视频和图片生成 API
支持捕获:
1. 文生图 (Text-to-Image)
2. 图生视频 (Image-to-Video)
3. 多图生视频 (Multi-Image-to-Video)
"""

import asyncio
import json
import os
from datetime import datetime
from playwright.async_api import async_playwright

# 输出目录
OUTPUT_DIR = "api_captures"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 捕获的请求列表
captured_requests = []

async def handle_request(route, request):
    """拦截并记录请求"""
    url = request.url
    method = request.method
    
    # 只捕获 Google API 相关的请求
    if "googleapis.com" in url or "google" in url:
        request_data = {
            "timestamp": datetime.now().isoformat(),
            "method": method,
            "url": url,
            "headers": dict(request.headers),
            "post_data": None
        }
        
        # 捕获 POST 请求的 body
        if method == "POST":
            try:
                post_data = request.post_data
                if post_data:
                    try:
                        request_data["post_data"] = json.loads(post_data)
                    except:
                        request_data["post_data"] = post_data
            except:
                pass
        
        print(f"📤 捕获请求: {method} {url[:80]}...")
        
        # 继续请求并捕获响应
        response = await route.fetch()
        
        try:
            response_body = await response.body()
            try:
                response_json = json.loads(response_body.decode('utf-8'))
                request_data["response"] = response_json
                request_data["response_status"] = response.status
                print(f"✅ 捕获响应: {response.status}")
            except:
                request_data["response"] = response_body.decode('utf-8', errors='ignore')[:500]
                request_data["response_status"] = response.status
        except Exception as e:
            print(f"⚠️ 响应解析失败: {e}")
        
        captured_requests.append(request_data)
        
        # 实时保存
        save_captures()
    
    # 继续请求
    await route.continue_()

def save_captures():
    """保存捕获的数据"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.join(OUTPUT_DIR, f"api_capture_{timestamp}.json")
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(captured_requests, f, indent=2, ensure_ascii=False)
    
    print(f"💾 已保存 {len(captured_requests)} 个请求到: {filename}")

async def main():
    print("🚀 启动 API 捕获工具...")
    print("📋 操作指南:")
    print("   1. 浏览器将自动打开 Google Flow 页面")
    print("   2. 请手动登录您的 Google 账号")
    print("   3. 依次进行以下操作:")
    print("      - 文生图 (Text-to-Image)")
    print("      - 图生视频 (Image-to-Video)")
    print("      - 多图生视频 (Multi-Image-to-Video)")
    print("   4. 完成后关闭浏览器窗口，脚本会自动保存数据")
    print("\n⏳ 正在启动浏览器...\n")
    
    async with async_playwright() as p:
        # 启动 Chrome 浏览器 (非无头模式)
        browser = await p.chromium.launch(
            headless=False,
            channel="chrome",  # 使用本地安装的 Chrome
            args=[
                '--disable-blink-features=AutomationControlled',
                '--no-sandbox'
            ]
        )
        
        # 创建新的浏览器上下文
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
        )
        
        # 创建新页面
        page = await context.new_page()
        
        # 拦截所有请求
        await page.route("**/*", handle_request)
        
        # 导航到 Google Flow
        print("🌐 正在打开 Google Flow...")
        await page.goto("https://labs.google/fx/tools/flow")
        
        print("\n✅ 浏览器已打开，请开始操作...")
        print("💡 提示: 关闭浏览器窗口即可结束捕获\n")
        
        # 等待用户关闭浏览器
        try:
            await page.wait_for_timeout(3600000)  # 最多等待 1 小时
        except:
            pass
        
        print("\n🛑 浏览器已关闭")
        save_captures()
        
        await browser.close()
    
    print(f"\n✅ 捕获完成! 共捕获 {len(captured_requests)} 个请求")
    print(f"📁 数据已保存到: {OUTPUT_DIR}/")

if __name__ == "__main__":
    asyncio.run(main())
