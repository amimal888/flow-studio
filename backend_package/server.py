import os
import subprocess
import base64
import json
import threading
import uuid
import time
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

# 尝试从 generator 导入核心函数
try:
    from generator import generate_images, load_tokens, save_image, upload_image, ASPECT_RATIOS
except ImportError:
    # 如果运行路径不对，可能需要调整 path，这里假设在同一目录下
    import sys
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    from generator import generate_images, load_tokens, save_image, upload_image, ASPECT_RATIOS

app = Flask(__name__)
CORS(app)  # 允许所有跨域请求

# 请自行填写你的项目 ID 与 API KEY（如果需要）
PROJECT_ID = "5fe1fc85-fe1f-4c55-971c-fa9ef0a46715"

# 简单的内存任务存储 (生产环境建议使用 Redis 或数据库)
JOBS = {}
OUTPUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '../outputs'))

# 确保输出目录存在
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

@app.route('/generate', methods=['POST'])
def generate():
    """单次或批量生成接口 - 支持多图上传 (Blend/Multi-Image)"""
    data = request.get_json()
    if not data:
        return jsonify({"error": "No JSON payload"}), 400
    
    prompt = data.get('prompt')
    if not prompt:
        return jsonify({"error": "Missing prompt"}), 400
        
    image_input = data.get('image')  # 可以是 URL、dataURL、本地路径，或者是它们的列表
    count = int(data.get('count', 1))
    aspect = data.get('aspect', 'IMAGE_ASPECT_RATIO_LANDSCAPE')

    # 映射宽高比参数
    ratio_map = {
        'IMAGE_ASPECT_RATIO_LANDSCAPE': '16:9',
        'IMAGE_ASPECT_RATIO_PORTRAIT': '9:16',
        'IMAGE_ASPECT_RATIO_SQUARE': '1:1'
    }
    ratio_val = ratio_map.get(aspect, '16:9')
    aspect_ratio = ASPECT_RATIOS.get(ratio_val, 'IMAGE_ASPECT_RATIO_LANDSCAPE')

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
    
    # 规范化图片输入为列表
    input_images_list = []
    if isinstance(image_input, list):
        input_images_list = image_input
    elif image_input:
        input_images_list = [image_input]
    
    # 1. 上传所有图片获取 Blob Keys
    image_blob_keys = []
    if input_images_list:
        print(f"🖼️ 正在处理 {len(input_images_list)} 张输入图片...")
        
        for img_source in input_images_list:
            temp_file = None
            image_path = None
            
            try:
                # 处理 Data URL
                if isinstance(img_source, str) and img_source.startswith('data:image'):
                    header, encoded = img_source.split(',', 1)
                    image_bytes = base64.b64decode(encoded)
                    temp_file = os.path.join(OUTPUT_DIR, f'temp_upload_{uuid.uuid4()}.jpg')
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

    # 2. 调用生成函数 (一次性传入所有 keys)
    all_results = []
    try:
        # 重新导入以确保获取最新修改
        from generator import generate_images
        
        mode_str = f"图生图 (参考图: {len(image_blob_keys)}张)" if image_blob_keys else "文生图"
        print(f"🚀 开始生成 [{mode_str}] (Prompt: {prompt[:30]}...)...")
        
        images_data = generate_images(
            prompt=prompt,
            project_id=PROJECT_ID,
            token_data=token_data,
            cookies_data=cookies_data,
            num_images=count,
            aspect_ratio=aspect_ratio,
            image_blob_keys=image_blob_keys # 传入列表
        )
        
        if images_data:
            for img in images_data:
                fife_url = img.get('fife_url')
                if fife_url:
                    all_results.append({
                        'url': fife_url,
                        'type': 'url',
                        'provider': 'google_direct_link'
                    })
                else:
                    encoded_image = img.get('encoded_image')
                    if encoded_image:
                        all_results.append({
                            'image': f'data:image/jpeg;base64,{encoded_image}',
                            'type': 'base64',
                            'provider': 'base64_fallback'
                        })
                        
    except Exception as e:
        print(f"❌ 生成过程出错: {e}")
        import traceback
        traceback.print_exc()

    if not all_results:
         return jsonify({"error": "Generation failed"}), 500

    return jsonify({"images": all_results})


# --- 批量 API 实现 ---

def process_batch_job(job_id, tasks, project_id):
    """后台处理线程 - 支持文生图和图生图"""
    print(f"🚀 [Job {job_id}] 开始处理 {len(tasks)} 个任务")
    JOBS[job_id]['status'] = 'processing'
    
    # 获取 Token
    tokens = load_tokens()
    if not tokens:
        JOBS[job_id]['status'] = 'failed'
        JOBS[job_id]['error'] = 'No tokens available'
        print(f"❌ [Job {job_id}] 失败: 无可用 Token")
        return

    token_data = tokens[0] # 使用第一个可用 token
    # 尝试加载 cookies (如果存在)
    cookies_data = None
    cookies_file = os.path.join(os.path.dirname(__file__), 'cookies.json')
    if os.path.exists(cookies_file):
        try:
            with open(cookies_file, 'r') as f:
                cookies_data = json.load(f)
        except:
            pass

    results = []
    total = len(tasks)
    
    for idx, task in enumerate(tasks):
        JOBS[job_id]['progress'] = f"{idx}/{total}"
        
        prompt = task.get('prompt')
        count = int(task.get('count', 1))
        ratio = task.get('ratio', '16:9')
        # 支持 'image' 或 'images' 字段
        task_images = task.get('image') or task.get('images')
        
        # 映射宽高比
        aspect_ratio = ASPECT_RATIOS.get(ratio, 'IMAGE_ASPECT_RATIO_LANDSCAPE')
        
        # 处理该任务的图片上传 (如果有)
        image_blob_keys = []
        if task_images:
            input_images_list = task_images if isinstance(task_images, list) else [task_images]
            print(f"   [Job {job_id}] 任务 {idx+1}: 处理 {len(input_images_list)} 张参考图...")
            
            for img_source in input_images_list:
                temp_file = None
                image_path = None
                try:
                    # Data URL
                    if isinstance(img_source, str) and img_source.startswith('data:image'):
                        header, encoded = img_source.split(',', 1)
                        image_bytes = base64.b64decode(encoded)
                        temp_file = os.path.join(OUTPUT_DIR, f'temp_batch_{uuid.uuid4()}.jpg')
                        with open(temp_file, 'wb') as f:
                            f.write(image_bytes)
                        image_path = temp_file
                    # URL
                    elif isinstance(img_source, str) and img_source.startswith(('http://', 'https://')):
                        image_path = img_source
                    # Local Path
                    elif isinstance(img_source, str) and os.path.exists(img_source):
                        image_path = img_source
                    
                    if image_path:
                        blob_key = upload_image(image_path, token_data, cookies_data)
                        if blob_key:
                            image_blob_keys.append(blob_key)
                except Exception as e:
                    print(f"❌ [Job {job_id}] 图片上传失败: {e}")
                finally:
                    if temp_file and os.path.exists(temp_file):
                        try: os.remove(temp_file) 
                        except: pass

        print(f"   [Job {job_id}] 正在生成 ({idx+1}/{total}): {prompt[:20]}...")
        
        try:
            # 调用生成函数
            images = generate_images(
                prompt=prompt,
                project_id=project_id,
                token_data=token_data,
                cookies_data=cookies_data,
                num_images=count,
                aspect_ratio=aspect_ratio,
                image_blob_keys=image_blob_keys # 传入该任务的参考图 keys
            )
            
            if images:
                for img in images:
                    fife_url = img.get('fife_url')
                    result_item = {
                        'prompt': prompt,
                        'task_id': idx,
                        'input_images_count': len(image_blob_keys)
                    }
                    
                    if fife_url:
                        result_item.update({
                            'url': fife_url,
                            'type': 'url',
                            'provider': 'google_direct_link'
                        })
                    else:
                        encoded_image = img.get('encoded_image')
                        if encoded_image:
                            result_item.update({
                                'image': f'data:image/jpeg;base64,{encoded_image}',
                                'type': 'base64',
                                'provider': 'base64_fallback'
                            })
                    results.append(result_item)
            
            time.sleep(1) # 速率限制
            
        except Exception as e:
            print(f"❌ [Job {job_id}] 任务 {idx} 失败: {e}")
            
    JOBS[job_id]['results'] = results
    JOBS[job_id]['status'] = 'completed'
    JOBS[job_id]['progress'] = f"{total}/{total}"
    print(f"✅ [Job {job_id}] 完成")

@app.route('/api/batch', methods=['POST'])
def create_batch_job():
    """
    创建批量任务
    Payload: {
        "tasks": [
            {"prompt": "cat", "count": 1, "ratio": "16:9"},
            {"prompt": "dog", "count": 2, "ratio": "1:1"}
        ],
        "project_id": "optional..."
    }
    """
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No JSON payload'}), 400
        
    tasks = data.get('tasks')
    if not tasks or not isinstance(tasks, list):
        return jsonify({'error': 'Invalid tasks format. Expected a list.'}), 400
        
    project_id = data.get('project_id', PROJECT_ID)
    
    job_id = str(uuid.uuid4())
    JOBS[job_id] = {
        'id': job_id,
        'status': 'queued',
        'submitted_at': time.time(),
        'total_tasks': len(tasks),
        'progress': f"0/{len(tasks)}",
        'results': []
    }
    
    # 启动后台线程
    thread = threading.Thread(target=process_batch_job, args=(job_id, tasks, project_id))
    thread.daemon = True # 设置为守护线程，主程序退出时自动结束
    thread.start()
    
    return jsonify({
        'job_id': job_id, 
        'status': 'queued',
        'message': f'Batch job started with {len(tasks)} tasks.'
    })

@app.route('/api/batch/<job_id>', methods=['GET'])
def get_batch_status(job_id):
    """查询任务状态"""
    job = JOBS.get(job_id)
    if not job:
        return jsonify({'error': 'Job not found'}), 404
    return jsonify(job)

@app.route('/outputs/<path:filename>')
def serve_output_file(filename):
    """提供生成图片的访问"""
    return send_from_directory(OUTPUT_DIR, filename)

if __name__ == '__main__':
    # 0.0.0.0 让局域网都能访问，debug 方便调试
    app.run(host='0.0.0.0', port=5001, debug=True)
