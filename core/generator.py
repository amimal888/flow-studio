#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量图片生成脚本 V3 - 全功能版
支持:
1. 文生图 (T2I)
2. 图生图 (I2I) - 支持上传参考图片
3. 自定义宽高比 (16:9, 9:16, 1:1)
4. 自定义生成数量
5. 自动保存进度
"""

import json
import base64
import requests
import time
import os
import random
import argparse
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional


# ==================== 配置区域 ====================
OUTPUT_DIR = "output_images"
COOKIES_FILE = "cookies.json"
TOKEN_FILES = ["token.txt", "auth_token.txt"]
PROGRESS_FILE = "batch_progress_v3.json"

# 默认项目ID
DEFAULT_PROJECT_ID = "5fe1fc85-fe1f-4c55-971c-fa9ef0a46715"

# API配置
API_BASE_URL = "https://aisandbox-pa.googleapis.com/v1"
API_KEY = "AIzaSyBtrm0o5ab1c-Ec8ZuLcGt3oJAA5VWt3pY"

# 宽高比映射
ASPECT_RATIOS = {
    "16:9": "IMAGE_ASPECT_RATIO_LANDSCAPE",
    "9:16": "IMAGE_ASPECT_RATIO_PORTRAIT",
    "1:1": "IMAGE_ASPECT_RATIO_SQUARE"
}


# ==================== 辅助函数 ====================
def load_tokens() -> List[str]:
    """加载所有可用的token"""
    tokens = []
    
    for filename in TOKEN_FILES:
        if os.path.exists(filename):
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    content = f.read().strip()
                    if content:
                        tokens.append(content)
            except Exception as e:
                print(f"⚠ 读取 {filename} 失败: {e}")
    
    return tokens


def get_auth_headers(token_data: tuple, cookies_data: List[Dict] = None) -> Dict:
    """构建认证头"""
    token = token_data if isinstance(token_data, str) else token_data[0]
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Referer": "https://labs.google/",
        "Origin": "https://labs.google"
    }
    
    # 添加 Cookie
    if cookies_data:
        cookie_str = "; ".join([f"{c['name']}={c['value']}" for c in cookies_data])
        headers["Cookie"] = cookie_str
        
    return headers


def generate_session_id() -> str:
    """生成带分号的时间戳 Session ID"""
    return f";{int(time.time() * 1000)}"


def save_image(base64_data: str, prompt: str, index: int) -> str:
    """保存图片到本地"""
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        
    # 清理文件名
    safe_prompt = "".join([c for c in prompt if c.isalnum() or c in (' ', '-', '_')]).strip()[:50]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{index}_{safe_prompt}.png"
    filepath = os.path.join(OUTPUT_DIR, filename)
    
    try:
        image_data = base64.b64decode(base64_data)
        with open(filepath, "wb") as f:
            f.write(image_data)
        print(f"💾 图片已保存: {filepath}")
        return filepath
    except Exception as e:
        print(f"❌ 保存图片失败: {e}")
        return ""


def upload_image(image_source: str, token_data: tuple, cookies_data: List[Dict] = None) -> Optional[str]:
    """
    上传图片获取 mediaGenerationId
    image_source: 可以是本地文件路径，也可以是 URL
    """
    url = f"{API_BASE_URL}:uploadUserImage?key={API_KEY}"
    headers = get_auth_headers(token_data, cookies_data)
    
    try:
        image_data = None
        mime_type = "image/jpeg"
        
        # 1. 处理 URL
        if image_source.startswith(('http://', 'https://')):
            print(f"⬇️ 正在下载参考图: {image_source[:50]}...")
            resp = requests.get(image_source, timeout=30)
            if resp.status_code == 200:
                image_data = resp.content
                if image_source.lower().endswith('.png'):
                    mime_type = "image/png"
            else:
                print(f"❌ 下载参考图失败: {resp.status_code}")
                return None
                
        # 2. 处理本地文件
        elif os.path.exists(image_source):
            print(f"📂 读取本地参考图: {image_source}")
            with open(image_source, 'rb') as f:
                image_data = f.read()
            if image_source.lower().endswith('.png'):
                mime_type = "image/png"
                
        else:
            print(f"❌ 找不到图片源: {image_source}")
            return None

        if not image_data:
            return None

        # Base64 编码
        b64_image = base64.b64encode(image_data).decode('utf-8')
        
        payload = {
            "imageInput": {
                "rawImageBytes": b64_image,
                "mimeType": mime_type,
                "isUserUploaded": True,
                "aspectRatio": "IMAGE_ASPECT_RATIO_LANDSCAPE" # 默认比例，似乎不影响上传
            },
            "clientContext": {
                "sessionId": generate_session_id(),
                "tool": "ASSET_MANAGER"
            }
        }
        
        print(f"⬆️ 正在上传图片到 Google...")
        response = requests.post(url, json=payload, headers=headers, timeout=60)
        
        if response.status_code == 200:
            result = response.json()
            media_id = result.get('mediaGenerationId', {}).get('mediaGenerationId')
            if media_id:
                print(f"✅ 图片上传成功! ID: {media_id[:20]}...")
                return media_id
            else:
                print(f"❌ 上传响应中未找到 ID: {result}")
                return None
        else:
            print(f"❌ 上传失败 (状态码: {response.status_code})")
            print(f"   响应: {response.text[:200]}")
            return None
            
    except Exception as e:
        print(f"❌ 上传异常: {e}")
        return None


def generate_images(
    prompt: str,
    project_id: str,
    token_data: tuple,
    cookies_data: List[Dict] = None,
    num_images: int = 2,
    aspect_ratio: str = "IMAGE_ASPECT_RATIO_LANDSCAPE",
    image_blob_keys: List[str] = None,  # Changed to list
    image_base64: str = None
) -> Optional[List[Dict]]:
    """
    生成图片 (支持 T2I 和 I2I)
    image_blob_keys: 支持传入多个参考图的 MediaID
    """
    url = f"{API_BASE_URL}/projects/{project_id}/flowMedia:batchGenerateImages?key={API_KEY}"
    
    session_id = generate_session_id()
    requests_data = []
    
    # 构建 imageInputs
    image_inputs = []
    if image_blob_keys and isinstance(image_blob_keys, list):
        # 支持多图输入 (Blend/Multi-Image I2I)
        for key in image_blob_keys:
            image_inputs.append({
                "name": key,
                "imageInputType": "IMAGE_INPUT_TYPE_REFERENCE"
            })
    elif image_base64:
        # 备用：直接传递 Base64 数据
        image_inputs.append({
            "imageInput": {
                "rawImageBytes": image_base64
            }
        })
    
    for i in range(num_images):
        seed = random.randint(100000, 999999)
        request_item = {
            "clientContext": {
                "sessionId": session_id,
                "tool": "PINHOLE"
            },
            "seed": seed,
            "imageModelName": "GEM_PIX_2",
            "imageAspectRatio": aspect_ratio,
            "prompt": prompt,
            "imageInputs": image_inputs
        }
        requests_data.append(request_item)
    
    payload = {
        "requests": requests_data
    }
    
    headers = get_auth_headers(token_data, cookies_data)
    
    try:
        mode_str = "图生图 (I2I)" if (image_blob_keys or image_base64) else "文生图 (T2I)"
        print(f"📤 发送生图请求 [{mode_str}]...")
        print(f"   提示词: {prompt}")
        print(f"   数量: {num_images} 张 | 比例: {aspect_ratio}")
        
        response = requests.post(url, json=payload, headers=headers, timeout=120)
        
        if response.status_code == 200:
            result = response.json()
            
            # DEBUG: 保存完整的原始响应以检查是否有 URL
            try:
                with open("debug_response.json", "w", encoding="utf-8") as f:
                    json.dump(result, f, indent=2, ensure_ascii=False)
                print("🐛 已保存原始响应到 core/debug_response.json")
            except Exception as e:
                print(f"⚠️ 保存调试信息失败: {e}")

            if 'media' in result:
                images = []
                for media_item in result['media']:
                    if 'image' in media_item and 'generatedImage' in media_item['image']:
                        gen_img = media_item['image']['generatedImage']
                        
                        # 🔗 优先提取 Google 的直链 URL (fifeUrl)
                        fife_url = gen_img.get('fifeUrl')
                        
                        # 备用：尝试其他可能的 URL 字段
                        if not fife_url:
                            fife_url = media_item.get('url')
                        if not fife_url and 'image' in media_item:
                            fife_url = media_item['image'].get('url')
                        
                        image_data = {
                            'name': media_item.get('name', ''),
                            'workflow_id': media_item.get('workflowId', ''),
                            'fife_url': fife_url,  # ✨ Google 直链
                            'encoded_image': gen_img.get('encodedImage', ''),  # 保留 Base64 作为备用
                            'prompt': gen_img.get('prompt', '')  # 附加提示词信息
                        }
                        images.append(image_data)
                        
                        # 打印直链信息
                        if fife_url:
                            print(f"   🔗 直链: {fife_url[:60]}...")
                        else:
                            print(f"   ⚠️ 未找到直链，使用 Base64")
                            
                print(f"✅ 成功生成 {len(images)} 张图片!")
                return images
            else:
                print(f"❌ 响应中没有图片数据")
                # print(f"   响应: {json.dumps(result, indent=2, ensure_ascii=False)[:500]}...")
                return None
        else:
            print(f"❌ 生成失败 (状态码: {response.status_code})")
            print(f"   响应: {response.text[:500]}")
            return None
            
    except Exception as e:
        print(f"❌ 请求异常: {e}")
        return None


def load_progress() -> Dict:
    if os.path.exists(PROGRESS_FILE):
        try:
            with open(PROGRESS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    return {"completed": [], "failed": []}


def save_progress(progress: Dict):
    try:
        with open(PROGRESS_FILE, 'w', encoding='utf-8') as f:
            json.dump(progress, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"⚠ 保存进度失败: {e}")


def main():
    parser = argparse.ArgumentParser(description="批量图片生成脚本 V3")
    
    # 基础参数
    parser.add_argument("mode", choices=["test", "batch"], help="运行模式: test(单次测试) 或 batch(批量生成)")
    parser.add_argument("--prompt", help="提示词 (仅 test 模式需要)")
    parser.add_argument("--file", help="提示词文件路径 (仅 batch 模式需要)")
    parser.add_argument("--project-id", default=DEFAULT_PROJECT_ID, help="Google Cloud Project ID")
    
    # 高级参数
    parser.add_argument("--count", type=int, default=1, help="每条提示词生成的图片数量")
    parser.add_argument("--ratio", choices=["16:9", "9:16", "1:1"], default="16:9", help="图片宽高比")
    parser.add_argument("--image", help="参考图片路径或URL (仅 test 模式)")
    
    args = parser.parse_args()
    
    # 加载 Token
    tokens = load_tokens()
    if not tokens:
        print("❌ 未找到有效的 Token，请检查 token.txt")
        return
    
    token_data = tokens[0]
    print(f"🔑 使用 Token: {token_data[:10]}...")
    
    # 加载 Cookies
    cookies_data = None
    if os.path.exists(COOKIES_FILE):
        try:
            with open(COOKIES_FILE, 'r') as f:
                cookies_data = json.load(f)
            print("🍪 已加载 Cookies")
        except:
            print("⚠ Cookies 加载失败")

    aspect_ratio = ASPECT_RATIOS.get(args.ratio, "IMAGE_ASPECT_RATIO_LANDSCAPE")

    # ==================== TEST 模式 ====================
    if args.mode == "test":
        if not args.prompt:
            print("❌ test 模式需要提供 --prompt 参数")
            return
            
        image_blob_key = None
        if args.image:
            image_blob_key = upload_image(args.image, token_data, cookies_data)
            
        # 注意：这里为了兼容旧的 main 函数调用，我们把单个 key 放入 list
        keys_list = [image_blob_key] if image_blob_key else None

        images = generate_images(
            prompt=args.prompt,
            project_id=args.project_id,
            token_data=token_data,
            cookies_data=cookies_data,
            num_images=args.count,
            aspect_ratio=aspect_ratio,
            image_blob_keys=keys_list # 传递 list
        )
        
        if images:
            for idx, img in enumerate(images):
                if img.get('encoded_image'):
                    save_image(img['encoded_image'], args.prompt, idx)
                elif img.get('fife_url'):
                    print(f"🔗 图片 URL: {img['fife_url']}")

    # ==================== BATCH 模式 ====================
    elif args.mode == "batch":
        if not args.file:
            print("❌ batch 模式需要提供 --file 参数")
            return
            
        if not os.path.exists(args.file):
            print(f"❌ 找不到文件: {args.file}")
            return
            
        with open(args.file, 'r', encoding='utf-8') as f:
            prompts = [line.strip() for line in f if line.strip()]
            
        print(f"📋 加载了 {len(prompts)} 条提示词")
        
        progress = load_progress()
        completed_prompts = set(p['prompt'] for p in progress['completed'])
        
        for i, prompt in enumerate(prompts):
            if prompt in completed_prompts:
                print(f"⏭️ 跳过已完成: {prompt[:20]}...")
                continue
                
            print(f"\n[{i+1}/{len(prompts)}] 正在生成: {prompt}")
            
            images = generate_images(
                prompt=prompt,
                project_id=args.project_id,
                token_data=token_data,
                cookies_data=cookies_data,
                num_images=args.count,
                aspect_ratio=aspect_ratio
            )
            
            if images:
                # 保存结果
                for idx, img in enumerate(images):
                    if img.get('encoded_image'):
                        save_image(img['encoded_image'], prompt, idx)
                
                progress['completed'].append({
                    "prompt": prompt,
                    "timestamp": datetime.now().isoformat(),
                    "count": len(images)
                })
                save_progress(progress)
                
            else:
                print("❌ 生成失败")
                progress['failed'].append({
                    "prompt": prompt,
                    "timestamp": datetime.now().isoformat()
                })
                save_progress(progress)
            
            # 随机延时，避免频率限制
            time.sleep(random.uniform(2, 5))


if __name__ == "__main__":
    main()
