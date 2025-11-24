#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
mitmproxy 脚本 - 捕获 Google Flow API 请求
使用本地浏览器 + mitmproxy 代理进行抓包
"""

import json
import os
from datetime import datetime
from mitmproxy import http

# 输出目录
OUTPUT_DIR = "api_captures"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 捕获的请求列表
captured_requests = []

def request(flow: http.HTTPFlow) -> None:
    """拦截请求"""
    url = flow.request.pretty_url
    
    # 只捕获 Google API 相关的请求
    if "googleapis.com" in url or ("google" in url and ("flow" in url or "image" in url or "video" in url)):
        request_data = {
            "timestamp": datetime.now().isoformat(),
            "method": flow.request.method,
            "url": url,
            "headers": dict(flow.request.headers),
            "post_data": None
        }
        
        # 捕获 POST 请求的 body
        if flow.request.method == "POST" and flow.request.content:
            try:
                content = flow.request.content.decode('utf-8')
                try:
                    request_data["post_data"] = json.loads(content)
                except:
                    request_data["post_data"] = content[:1000]  # 限制长度
            except:
                pass
        
        print(f"📤 捕获请求: {flow.request.method} {url[:80]}...")
        
        # 临时保存
        flow.metadata["captured_data"] = request_data

def response(flow: http.HTTPFlow) -> None:
    """拦截响应"""
    if "captured_data" in flow.metadata:
        request_data = flow.metadata["captured_data"]
        
        try:
            if flow.response.content:
                content = flow.response.content.decode('utf-8')
                try:
                    request_data["response"] = json.loads(content)
                except:
                    request_data["response"] = content[:1000]
                
                request_data["response_status"] = flow.response.status_code
                print(f"✅ 捕获响应: {flow.response.status_code}")
        except Exception as e:
            print(f"⚠️ 响应解析失败: {e}")
        
        captured_requests.append(request_data)
        
        # 实时保存
        save_captures()

def save_captures():
    """保存捕获的数据"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.join(OUTPUT_DIR, f"api_capture_{timestamp}.json")
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(captured_requests, f, indent=2, ensure_ascii=False)
    
    print(f"💾 已保存 {len(captured_requests)} 个请求")
