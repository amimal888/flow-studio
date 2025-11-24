#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分析捕获的 API 数据，提取关键接口信息
"""

import json
import os
from collections import defaultdict

# 读取最新的捕获文件
captures_dir = "api_captures"
files = sorted([f for f in os.listdir(captures_dir) if f.endswith('.json')])
latest_file = os.path.join(captures_dir, files[-1])

print(f"📖 正在分析: {latest_file}\n")

with open(latest_file, 'r', encoding='utf-8') as f:
    data = json.load(f)

# 分类统计
api_categories = defaultdict(list)

for item in data:
    url = item.get('url', '')
    method = item.get('method', '')
    
    # 只关注 Google API 相关的请求
    if 'aisandbox-pa.googleapis.com' in url or 'flow' in url.lower():
        api_categories['Flow API'].append(item)
    elif 'storage.googleapis.com' in url and 'videofx' in url:
        api_categories['Storage/Media'].append(item)

print("=" * 80)
print("📊 API 分类统计")
print("=" * 80)

for category, items in api_categories.items():
    print(f"\n{category}: {len(items)} 个请求")
    
    # 显示前5个请求的URL
    for i, item in enumerate(items[:5]):
        print(f"  {i+1}. {item['method']} {item['url'][:100]}...")

# 提取关键接口
print("\n" + "=" * 80)
print("🔑 关键接口提取")
print("=" * 80)

key_apis = []

for item in data:
    url = item.get('url', '')
    method = item.get('method', '')
    
    # 图片/视频生成相关
    if 'batchGenerateImages' in url or 'generateVideo' in url or 'flowMedia' in url:
        key_apis.append({
            'type': '生成接口',
            'method': method,
            'url': url,
            'post_data': item.get('post_data'),
            'response': item.get('response')
        })
    
    # 上传接口
    elif 'uploadUserImage' in url or 'upload' in url.lower():
        key_apis.append({
            'type': '上传接口',
            'method': method,
            'url': url,
            'post_data': item.get('post_data')
        })

print(f"\n找到 {len(key_apis)} 个关键接口\n")

# 保存关键接口到新文件
output_file = "KEY_APIS_EXTRACTED.json"
with open(output_file, 'w', encoding='utf-8') as f:
    json.dump(key_apis, f, indent=2, ensure_ascii=False)

print(f"✅ 关键接口已保存到: {output_file}")

# 打印摘要
print("\n" + "=" * 80)
print("📋 接口摘要")
print("=" * 80)

for api in key_apis[:3]:  # 只显示前3个
    print(f"\n类型: {api['type']}")
    print(f"方法: {api['method']}")
    print(f"URL: {api['url'][:100]}...")
    if api.get('post_data'):
        print(f"请求体: {str(api['post_data'])[:200]}...")
