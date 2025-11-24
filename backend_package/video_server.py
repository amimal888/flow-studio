#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
视频生成服务器 - 独立运行，不影响图片生成
端口: 5002
"""

import os
import base64
import json
import uuid
import time
from flask import Flask, request, jsonify
from flask_cors import CORS

# 导入视频生成模块
try:
    from video_generator import (
        generate_video, check_video_status, wait_for_video,
        text_to_video, image_to_video, multi_image_to_video,
        VIDEO_MODELS, VIDEO_ASPECT_RATIOS, VIDEO_DURATIONS
    )
    from generator import load_tokens, upload_image
except ImportError:
    import sys
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    from video_generator import (
        generate_video, check_video_status, wait_for_video,
        text_to_video, image_to_video, multi_image_to_video,
        VIDEO_MODELS, VIDEO_ASPECT_RATIOS, VIDEO_DURATIONS
    )
    from generator import load_tokens, upload_image

app = Flask(__name__)
CORS(app)

PROJECT_ID = "5fe1fc85-fe1f-4c55-971c-fa9ef0a46715"
OUTPUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '../outputs'))

# 视频任务存储
VIDEO_TASKS = {}

if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)


@app.route('/video/generate', methods=['POST'])
def generate_video_api():
    """
    视频生成接口 - 支持文生视频、图生视频、多图生视频
    
    Payload:
    {
        "prompt": "视频描述",
        "images": ["image1_url", "image2_url"],  // 可选，不传则为文生视频
        "model": "veo_3.1_fast",  // 可选: veo_3.1_fast, veo_3.1_quality, veo_2_fast, veo_2_quality
        "duration": "5s",  // 可选: 5s, 8s
        "aspect_ratio": "16:9"  // 可选: 16:9, 9:16, 1:1
    }
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "No JSON payload"}), 400
    
    prompt = data.get('prompt')
    if not prompt:
        return jsonify({"error": "Missing prompt"}), 400
    
    images = data.get('images', [])
    model = data.get('model', 'veo_3.1_fast')
    duration = data.get('duration', '5s')
    aspect_ratio = data.get('aspect_ratio', '16:9')
    
    # 加载 Token
    tokens = load_tokens()
    if not tokens:
        return jsonify({"error": "No tokens available"}), 500
    
    token_data = tokens[0]
    
    # 加载 cookies
    cookies_data = None
    cookies_file = os.path.join(os.path.dirname(__file__), 'cookies.json')
    if os.path.exists(cookies_file):
        try:
            with open(cookies_file, 'r') as f:
                cookies_data = json.load(f)
        except:
            pass
    
    # 处理图片上传（如果有）
    image_blob_keys = []
    if images:
        print(f"🖼️ 正在处理 {len(images)} 张输入图片...")
        
        for img_source in images:
            temp_file = None
            image_path = None
            
            try:
                # 处理 Data URL
                if isinstance(img_source, str) and img_source.startswith('data:image'):
                    header, encoded = img_source.split(',', 1)
                    image_bytes = base64.b64decode(encoded)
                    temp_file = os.path.join(OUTPUT_DIR, f'temp_video_{uuid.uuid4()}.jpg')
                    with open(temp_file, 'wb') as f:
                        f.write(image_bytes)
                    image_path = temp_file
                    
                # 处理 HTTP URL
                elif isinstance(img_source, str) and img_source.startswith(('http://', 'https://')):
                    image_path = img_source
                    
                # 处理本地路径
                elif isinstance(img_source, str) and os.path.exists(img_source):
                    image_path = img_source
                    
                else:
                    print(f"⚠️ 不支持的图片格式: {str(img_source)[:50]}...")
                    continue

                # 上传图片
                if image_path:
                    blob_key = upload_image(
                        image_source=image_path,
                        token_data=token_data,
                        cookies_data=cookies_data
                    )
                    if blob_key:
                        image_blob_keys.append(blob_key)
                        print(f"✅ 图片上传成功! MediaID: {blob_key[:20]}...")
            
            except Exception as e:
                print(f"❌ 图片处理失败: {e}")
            
            finally:
                if temp_file and os.path.exists(temp_file):
                    try:
                        os.remove(temp_file)
                    except:
                        pass
    
    # 映射参数
    ratio_param = VIDEO_ASPECT_RATIOS.get(aspect_ratio, "VIDEO_ASPECT_RATIO_LANDSCAPE")
    duration_param = VIDEO_DURATIONS.get(duration, "VIDEO_DURATION_5S")
    
    # 调用生成函数
    try:
        result = generate_video(
            prompt=prompt,
            project_id=PROJECT_ID,
            token_data=token_data,
            cookies_data=cookies_data,
            image_blob_keys=image_blob_keys if image_blob_keys else None,
            model=model,
            aspect_ratio=ratio_param,
            duration=duration_param
        )
        
        if result and result.get('task_id'):
            task_id = result['task_id']
            
            # 存储任务信息
            VIDEO_TASKS[task_id] = {
                'task_id': task_id,
                'prompt': prompt,
                'model': model,
                'status': 'processing',
                'created_at': time.time(),
                'input_images_count': len(image_blob_keys)
            }
            
            return jsonify({
                'task_id': task_id,
                'status': 'processing',
                'message': 'Video generation task created'
            })
        else:
            return jsonify({"error": "Failed to create video generation task"}), 500
            
    except Exception as e:
        print(f"❌ 生成过程出错: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route('/video/status/<task_id>', methods=['GET'])
def get_video_status(task_id):
    """查询视频生成状态"""
    
    # 加载 Token
    tokens = load_tokens()
    if not tokens:
        return jsonify({"error": "No tokens available"}), 500
    
    token_data = tokens[0]
    
    # 加载 cookies
    cookies_data = None
    cookies_file = os.path.join(os.path.dirname(__file__), 'cookies.json')
    if os.path.exists(cookies_file):
        try:
            with open(cookies_file, 'r') as f:
                cookies_data = json.load(f)
        except:
            pass
    
    # 查询状态
    status = check_video_status(task_id, PROJECT_ID, token_data, cookies_data)
    
    if not status:
        return jsonify({'error': 'Failed to check status'}), 500
    
    # 更新本地任务记录
    if task_id in VIDEO_TASKS:
        VIDEO_TASKS[task_id]['status'] = status['status']
        if status['status'] == 'completed':
            VIDEO_TASKS[task_id]['video_url'] = status.get('video_url')
    
    return jsonify(status)


@app.route('/video/wait/<task_id>', methods=['GET'])
def wait_video_completion(task_id):
    """等待视频生成完成（阻塞式）"""
    
    max_wait = int(request.args.get('max_wait', 300))
    
    # 加载 Token
    tokens = load_tokens()
    if not tokens:
        return jsonify({"error": "No tokens available"}), 500
    
    token_data = tokens[0]
    
    # 加载 cookies
    cookies_data = None
    cookies_file = os.path.join(os.path.dirname(__file__), 'cookies.json')
    if os.path.exists(cookies_file):
        try:
            with open(cookies_file, 'r') as f:
                cookies_data = json.load(f)
        except:
            pass
    
    # 等待完成
    video_url = wait_for_video(
        task_id=task_id,
        project_id=PROJECT_ID,
        token_data=token_data,
        cookies_data=cookies_data,
        max_wait_time=max_wait
    )
    
    if video_url:
        return jsonify({
            'status': 'completed',
            'video_url': video_url
        })
    else:
        return jsonify({
            'status': 'failed',
            'error': 'Video generation failed or timed out'
        }), 500


@app.route('/video/tasks', methods=['GET'])
def list_video_tasks():
    """列出所有视频任务"""
    return jsonify({
        'tasks': list(VIDEO_TASKS.values()),
        'total': len(VIDEO_TASKS)
    })


if __name__ == '__main__':
    print("🎬 视频生成服务器启动")
    print("📍 端口: 5002")
    print("🔗 API 文档:")
    print("   POST /video/generate - 生成视频")
    print("   GET  /video/status/<task_id> - 查询状态")
    print("   GET  /video/wait/<task_id> - 等待完成")
    print("   GET  /video/tasks - 列出所有任务")
    app.run(host='0.0.0.0', port=5002, debug=True)
