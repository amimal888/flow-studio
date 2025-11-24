#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
视频生成模块 - 支持文生视频、图生视频、多图生视频
"""

import json
import base64
import requests
import time
import os
import random
from typing import List, Dict, Optional

# API配置
API_BASE_URL = "https://aisandbox-pa.googleapis.com/v1"
API_KEY = "AIzaSyBtrm0o5ab1c-Ec8ZuLcGt3oJAA5VWt3pY"

# 视频模型
VIDEO_MODELS = {
    "veo_3.1_fast": "VEO_3_1_FAST",
    "veo_3.1_quality": "VEO_3_1_QUALITY", 
    "veo_2_fast": "VEO_2_FAST",
    "veo_2_quality": "VEO_2_QUALITY"
}

# 视频宽高比
VIDEO_ASPECT_RATIOS = {
    "16:9": "VIDEO_ASPECT_RATIO_LANDSCAPE",
    "9:16": "VIDEO_ASPECT_RATIO_PORTRAIT",
    "1:1": "VIDEO_ASPECT_RATIO_SQUARE"
}

# 视频时长
VIDEO_DURATIONS = {
    "5s": "VIDEO_DURATION_5S",
    "8s": "VIDEO_DURATION_8S"
}


def get_auth_headers(token_data: str, cookies_data: List[Dict] = None) -> Dict:
    """构建认证头"""
    headers = {
        "Authorization": f"Bearer {token_data}",
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Referer": "https://labs.google/",
        "Origin": "https://labs.google"
    }
    
    if cookies_data:
        cookie_str = "; ".join([f"{c['name']}={c['value']}" for c in cookies_data])
        headers["Cookie"] = cookie_str
        
    return headers


def generate_session_id() -> str:
    """生成带分号的时间戳 Session ID"""
    return f";{int(time.time() * 1000)}"


def generate_video(
    prompt: str,
    project_id: str,
    token_data: str,
    cookies_data: List[Dict] = None,
    image_blob_keys: List[str] = None,
    model: str = "veo_3.1_fast",
    aspect_ratio: str = "VIDEO_ASPECT_RATIO_LANDSCAPE",
    duration: str = "VIDEO_DURATION_5S"
) -> Optional[Dict]:
    """
    生成视频 (支持文生视频、图生视频、多图生视频)
    
    Args:
        prompt: 视频描述提示词
        project_id: Google Cloud Project ID
        token_data: 认证 Token
        cookies_data: Cookies (可选)
        image_blob_keys: 参考图片的 MediaID 列表 (可选，不传则为文生视频)
        model: 视频模型，默认 veo_3.1_fast
        aspect_ratio: 视频比例
        duration: 视频时长
    
    Returns:
        包含任务信息的字典，需要轮询状态
    """
    url = f"{API_BASE_URL}/projects/{project_id}/flowMedia:generateVideo?key={API_KEY}"
    
    session_id = generate_session_id()
    
    # 构建请求体
    payload = {
        "clientContext": {
            "sessionId": session_id,
            "tool": "FLOW"
        },
        "prompt": prompt,
        "videoModelName": VIDEO_MODELS.get(model, "VEO_3_1_FAST"),
        "videoAspectRatio": aspect_ratio,
        "videoDuration": duration
    }
    
    # 如果有参考图片，添加 imageInputs
    if image_blob_keys and isinstance(image_blob_keys, list):
        payload["imageInputs"] = [
            {
                "name": key,
                "imageInputType": "IMAGE_INPUT_TYPE_KEYFRAME"
            }
            for key in image_blob_keys
        ]
    
    headers = get_auth_headers(token_data, cookies_data)
    
    try:
        mode_str = "文生视频" if not image_blob_keys else f"图生视频 (关键帧: {len(image_blob_keys)}张)"
        print(f"📤 发送视频生成请求 [{mode_str}]...")
        print(f"   提示词: {prompt}")
        print(f"   模型: {model}")
        print(f"   时长: {duration} | 比例: {aspect_ratio}")
        
        response = requests.post(url, json=payload, headers=headers, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            
            # 保存调试信息
            try:
                with open("debug_video_response.json", "w", encoding="utf-8") as f:
                    json.dump(result, f, indent=2, ensure_ascii=False)
                print("🐛 已保存原始响应到 debug_video_response.json")
            except Exception as e:
                print(f"⚠️ 保存调试信息失败: {e}")
            
            # 提取任务信息
            task_id = result.get('name', '')
            if task_id:
                print(f"✅ 视频生成任务已创建!")
                print(f"   任务 ID: {task_id}")
                return {
                    'task_id': task_id,
                    'status': 'processing',
                    'prompt': prompt,
                    'model': model
                }
            else:
                print(f"❌ 响应中未找到任务 ID")
                return None
        else:
            print(f"❌ 生成失败 (状态码: {response.status_code})")
            print(f"   响应: {response.text[:500]}")
            return None
            
    except Exception as e:
        print(f"❌ 请求异常: {e}")
        import traceback
        traceback.print_exc()
        return None


def check_video_status(
    task_id: str,
    project_id: str,
    token_data: str,
    cookies_data: List[Dict] = None
) -> Optional[Dict]:
    """
    查询视频生成状态
    
    Args:
        task_id: 任务 ID (从 generate_video 返回)
        project_id: Google Cloud Project ID
        token_data: 认证 Token
        cookies_data: Cookies (可选)
    
    Returns:
        包含状态和视频 URL 的字典
    """
    url = f"{API_BASE_URL}/{task_id}?key={API_KEY}"
    headers = get_auth_headers(token_data, cookies_data)
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            
            # 提取状态
            state = result.get('state', 'UNKNOWN')
            
            if state == 'SUCCEEDED':
                # 提取视频 URL
                video_url = None
                if 'video' in result and 'generatedVideo' in result['video']:
                    gen_video = result['video']['generatedVideo']
                    video_url = gen_video.get('fifeUrl') or gen_video.get('url')
                
                return {
                    'status': 'completed',
                    'state': state,
                    'video_url': video_url,
                    'result': result
                }
            elif state == 'FAILED':
                return {
                    'status': 'failed',
                    'state': state,
                    'error': result.get('error', 'Unknown error')
                }
            else:
                # PROCESSING, PENDING 等
                return {
                    'status': 'processing',
                    'state': state
                }
        else:
            print(f"❌ 查询失败 (状态码: {response.status_code})")
            return None
            
    except Exception as e:
        print(f"❌ 查询异常: {e}")
        return None


def wait_for_video(
    task_id: str,
    project_id: str,
    token_data: str,
    cookies_data: List[Dict] = None,
    max_wait_time: int = 300,
    poll_interval: int = 5
) -> Optional[str]:
    """
    等待视频生成完成并返回 URL
    
    Args:
        task_id: 任务 ID
        project_id: Google Cloud Project ID
        token_data: 认证 Token
        cookies_data: Cookies (可选)
        max_wait_time: 最大等待时间（秒）
        poll_interval: 轮询间隔（秒）
    
    Returns:
        视频 URL，失败返回 None
    """
    print(f"⏳ 等待视频生成完成...")
    start_time = time.time()
    
    while time.time() - start_time < max_wait_time:
        status = check_video_status(task_id, project_id, token_data, cookies_data)
        
        if not status:
            print("❌ 无法查询状态")
            return None
        
        if status['status'] == 'completed':
            print(f"✅ 视频生成完成!")
            return status.get('video_url')
        elif status['status'] == 'failed':
            print(f"❌ 视频生成失败: {status.get('error')}")
            return None
        else:
            print(f"   状态: {status.get('state')} - 继续等待...")
            time.sleep(poll_interval)
    
    print(f"❌ 超时: 等待超过 {max_wait_time} 秒")
    return None


# 便捷函数

def text_to_video(
    prompt: str,
    project_id: str,
    token_data: str,
    cookies_data: List[Dict] = None,
    model: str = "veo_3.1_fast",
    duration: str = "5s",
    aspect_ratio: str = "16:9"
) -> Optional[str]:
    """文生视频 - 便捷函数"""
    ratio_param = VIDEO_ASPECT_RATIOS.get(aspect_ratio, "VIDEO_ASPECT_RATIO_LANDSCAPE")
    duration_param = VIDEO_DURATIONS.get(duration, "VIDEO_DURATION_5S")
    
    result = generate_video(
        prompt=prompt,
        project_id=project_id,
        token_data=token_data,
        cookies_data=cookies_data,
        image_blob_keys=None,  # 文生视频不需要图片
        model=model,
        aspect_ratio=ratio_param,
        duration=duration_param
    )
    
    if result and result.get('task_id'):
        return wait_for_video(result['task_id'], project_id, token_data, cookies_data)
    return None


def image_to_video(
    image_blob_key: str,
    prompt: str,
    project_id: str,
    token_data: str,
    cookies_data: List[Dict] = None,
    model: str = "veo_3.1_fast",
    duration: str = "5s",
    aspect_ratio: str = "16:9"
) -> Optional[str]:
    """图生视频 - 便捷函数"""
    ratio_param = VIDEO_ASPECT_RATIOS.get(aspect_ratio, "VIDEO_ASPECT_RATIO_LANDSCAPE")
    duration_param = VIDEO_DURATIONS.get(duration, "VIDEO_DURATION_5S")
    
    result = generate_video(
        prompt=prompt,
        project_id=project_id,
        token_data=token_data,
        cookies_data=cookies_data,
        image_blob_keys=[image_blob_key],  # 单张图片
        model=model,
        aspect_ratio=ratio_param,
        duration=duration_param
    )
    
    if result and result.get('task_id'):
        return wait_for_video(result['task_id'], project_id, token_data, cookies_data)
    return None


def multi_image_to_video(
    image_blob_keys: List[str],
    prompt: str,
    project_id: str,
    token_data: str,
    cookies_data: List[Dict] = None,
    model: str = "veo_3.1_fast",
    duration: str = "8s",
    aspect_ratio: str = "16:9"
) -> Optional[str]:
    """多图生视频 - 便捷函数"""
    ratio_param = VIDEO_ASPECT_RATIOS.get(aspect_ratio, "VIDEO_ASPECT_RATIO_LANDSCAPE")
    duration_param = VIDEO_DURATIONS.get(duration, "VIDEO_DURATION_8S")
    
    result = generate_video(
        prompt=prompt,
        project_id=project_id,
        token_data=token_data,
        cookies_data=cookies_data,
        image_blob_keys=image_blob_keys,  # 多张图片
        model=model,
        aspect_ratio=ratio_param,
        duration=duration_param
    )
    
    if result and result.get('task_id'):
        return wait_for_video(result['task_id'], project_id, token_data, cookies_data)
    return None
