#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动提取 Chrome 浏览器的 Google 认证信息
支持完全自动化提取 Cookies 和 Token
"""

import os
import json
import sqlite3
import shutil
import platform
import requests
from pathlib import Path
from typing import Optional, List, Dict, Tuple

def get_chrome_cookie_db_path() -> Optional[str]:
    """获取 Chrome Cookie 数据库路径"""
    system = platform.system()
    
    if system == "Darwin":  # macOS
        return os.path.expanduser("~/Library/Application Support/Google/Chrome/Default/Cookies")
    elif system == "Linux":
        return os.path.expanduser("~/.config/google-chrome/Default/Cookies")
    elif system == "Windows":
        return os.path.expanduser(r"~\AppData\Local\Google\Chrome\User Data\Default\Network\Cookies")
    else:
        return None


def extract_google_cookies() -> Optional[List[Dict]]:
    """
    从 Chrome 提取 Google 相关的 Cookies
    
    Returns:
        Cookies 列表，格式: [{"name": "...", "value": "...", "domain": "..."}, ...]
    """
    cookie_db = get_chrome_cookie_db_path()
    
    if not cookie_db or not os.path.exists(cookie_db):
        print("❌ 未找到 Chrome Cookie 数据库")
        return None
    
    # 复制数据库到临时文件（避免锁定）
    temp_db = "temp_cookies.db"
    try:
        shutil.copy2(cookie_db, temp_db)
    except Exception as e:
        print(f"❌ 无法复制 Cookie 数据库: {e}")
        print("💡 提示: 请关闭 Chrome 浏览器后重试")
        return None
    
    try:
        conn = sqlite3.connect(temp_db)
        cursor = conn.cursor()
        
        # 查询 Google 相关的 cookies
        cursor.execute("""
            SELECT name, value, host_key, path, expires_utc, is_secure, is_httponly
            FROM cookies
            WHERE host_key LIKE '%google.com%' OR host_key LIKE '%.google%'
            ORDER BY creation_utc DESC
        """)
        
        cookies = []
        for row in cursor.fetchall():
            name, value, domain, path, expires, secure, httponly = row
            
            cookies.append({
                "name": name,
                "value": value,
                "domain": domain,
                "path": path,
                "expires": expires,
                "secure": bool(secure),
                "httpOnly": bool(httponly)
            })
        
        conn.close()
        os.remove(temp_db)
        
        if cookies:
            print(f"✅ 成功提取 {len(cookies)} 个 Google Cookies")
            return cookies
        else:
            print("⚠️ 未找到 Google 认证 Cookies")
            print("💡 提示: 请确保已在 Chrome 中登录 Google 账号")
            return None
            
    except Exception as e:
        print(f"❌ 提取 Cookies 失败: {e}")
        if os.path.exists(temp_db):
            os.remove(temp_db)
        return None


def extract_token_from_api(cookies: List[Dict], project_id: str = "5fe1fc85-fe1f-4c55-971c-fa9ef0a46715") -> Optional[str]:
    """
    通过访问 Google Flow API 自动提取 Token
    
    Args:
        cookies: Cookies 列表
        project_id: 项目 ID (任意有效的项目 ID)
    
    Returns:
        Token 字符串
    """
    print("\n🔍 正在通过 API 提取 Token...")
    
    # 构建 Cookie 字符串
    cookie_str = "; ".join([f"{c['name']}={c['value']}" for c in cookies])
    
    # 尝试访问项目 API
    url = f"https://labs.google/fx/_next/data/yakfGq-E6vVlBJty85Z07/vi/tools/flow/project/{project_id}.json?projectId={project_id}"
    
    headers = {
        "accept": "*/*",
        "accept-language": "zh-CN,zh;q=0.9,en;q=0.8",
        "cookie": cookie_str,
        "referer": "https://labs.google/fx/vi/tools/flow",
        "sec-ch-ua": '"Chromium";v="142", "Google Chrome";v="142", "Not_A Brand";v="99"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"macOS"',
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36",
        "x-nextjs-data": "1"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            # 尝试从响应中提取 Token
            # Token 可能在 pageProps.authToken 或其他位置
            page_props = data.get('pageProps', {})
            
            # 方法 1: 直接查找 authToken
            token = page_props.get('authToken')
            if token:
                print(f"✅ 成功提取 Token (方法 1): {token[:20]}...")
                return token
            
            # 方法 2: 查找 user 对象中的 token
            user = page_props.get('user', {})
            token = user.get('token') or user.get('authToken') or user.get('accessToken')
            if token:
                print(f"✅ 成功提取 Token (方法 2): {token[:20]}...")
                return token
            
            # 方法 3: 查找 session 对象
            session = page_props.get('session', {})
            token = session.get('token') or session.get('accessToken')
            if token:
                print(f"✅ 成功提取 Token (方法 3): {token[:20]}...")
                return token
            
            # 方法 4: 深度搜索整个响应
            token = deep_search_token(data)
            if token:
                print(f"✅ 成功提取 Token (深度搜索): {token[:20]}...")
                return token
            
            # 保存响应用于调试
            with open("debug_api_response.json", "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print("⚠️ 未在响应中找到 Token")
            print("🐛 完整响应已保存到 debug_api_response.json")
            
        else:
            print(f"❌ API 请求失败: {response.status_code}")
            print(f"   响应: {response.text[:200]}")
            
    except Exception as e:
        print(f"❌ 提取 Token 失败: {e}")
        import traceback
        traceback.print_exc()
    
    return None


def deep_search_token(obj, depth=0, max_depth=10) -> Optional[str]:
    """深度搜索 JSON 对象中的 Token"""
    if depth > max_depth:
        return None
    
    if isinstance(obj, dict):
        # 检查常见的 token 字段名
        for key in ['token', 'authToken', 'accessToken', 'bearerToken', 'authorization']:
            if key in obj and isinstance(obj[key], str) and len(obj[key]) > 50:
                return obj[key]
        
        # 递归搜索
        for value in obj.values():
            result = deep_search_token(value, depth + 1, max_depth)
            if result:
                return result
    
    elif isinstance(obj, list):
        for item in obj:
            result = deep_search_token(item, depth + 1, max_depth)
            if result:
                return result
    
    return None


def save_cookies(cookies: List[Dict], output_file: str = "cookies.json"):
    """保存 Cookies 到文件"""
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(cookies, f, indent=2)
        print(f"💾 Cookies 已保存到: {output_file}")
        return True
    except Exception as e:
        print(f"❌ 保存 Cookies 失败: {e}")
        return False


def save_token(token: str, output_file: str = "token.txt"):
    """保存 Token 到文件"""
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(token)
        print(f"💾 Token 已保存到: {output_file}")
        return True
    except Exception as e:
        print(f"❌ 保存 Token 失败: {e}")
        return False


def auto_refresh_auth(project_id: str = "5fe1fc85-fe1f-4c55-971c-fa9ef0a46715") -> Tuple[bool, bool]:
    """
    自动刷新认证信息（Cookies 和 Token）
    
    Args:
        project_id: Google Flow 项目 ID
    
    Returns:
        (cookies_success, token_success)
    """
    print("\n🔄 正在自动刷新认证信息...")
    print("=" * 60)
    
    # 1. 提取 Cookies
    cookies = extract_google_cookies()
    cookies_success = False
    if cookies:
        cookies_success = save_cookies(cookies)
    else:
        print("❌ Cookies 提取失败")
        return False, False
    
    # 2. 使用 Cookies 提取 Token
    token = extract_token_from_api(cookies, project_id)
    token_success = False
    if token:
        token_success = save_token(token)
    else:
        print("\n⚠️ Token 自动提取失败，尝试备用方法...")
        print("💡 请手动更新 token.txt:")
        print("   1. 打开 Chrome 浏览器")
        print("   2. 访问 https://labs.google/fx/tools/flow")
        print("   3. 打开开发者工具 (F12) -> Network")
        print("   4. 找到任意 API 请求")
        print("   5. 复制 Authorization: Bearer 后面的 Token")
        print("   6. 保存到 token.txt")
    
    print("\n" + "=" * 60)
    print(f"📊 结果:")
    print(f"   Cookies: {'✅ 成功' if cookies_success else '❌ 失败'}")
    print(f"   Token:   {'✅ 成功' if token_success else '❌ 失败'}")
    
    return cookies_success, token_success


def check_auth_validity() -> Dict[str, bool]:
    """
    检查认证信息是否有效
    
    Returns:
        {"cookies": bool, "token": bool}
    """
    result = {
        "cookies": False,
        "token": False
    }
    
    # 检查 cookies.json
    if os.path.exists("cookies.json"):
        try:
            with open("cookies.json", 'r') as f:
                cookies = json.load(f)
                if cookies and len(cookies) > 0:
                    result["cookies"] = True
        except:
            pass
    
    # 检查 token.txt
    if os.path.exists("token.txt"):
        try:
            with open("token.txt", 'r') as f:
                token = f.read().strip()
                if token and len(token) > 20:
                    result["token"] = True
        except:
            pass
    
    return result


if __name__ == "__main__":
    print("🔐 Google 认证信息自动提取工具 v2.0")
    print("=" * 60)
    print("✨ 新功能: 完全自动化提取 Cookies 和 Token")
    print("=" * 60)
    
    # 检查当前认证状态
    status = check_auth_validity()
    print(f"\n当前状态:")
    print(f"  Cookies: {'✅ 有效' if status['cookies'] else '❌ 无效'}")
    print(f"  Token:   {'✅ 有效' if status['token'] else '❌ 无效'}")
    
    # 询问是否刷新
    print("\n是否刷新认证信息? (y/n): ", end="")
    choice = input().strip().lower()
    
    if choice == 'y':
        # 询问项目 ID（可选）
        print("\n请输入项目 ID (直接回车使用默认值): ", end="")
        project_id = input().strip()
        if not project_id:
            project_id = "5fe1fc85-fe1f-4c55-971c-fa9ef0a46715"
        
        cookies_ok, token_ok = auto_refresh_auth(project_id)
        
        if cookies_ok and token_ok:
            print("\n🎉 认证信息刷新成功! 可以开始使用了")
        elif cookies_ok:
            print("\n⚠️ Cookies 刷新成功，但 Token 需要手动更新")
        else:
            print("\n❌ 认证信息刷新失败")
    else:
        print("已取消")
