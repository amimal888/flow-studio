#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
认证管理器 - 自动检测和刷新认证信息
"""

import os
import json
import time
from typing import Optional, List, Dict, Tuple

# 认证文件路径
COOKIES_FILE = "cookies.json"
TOKEN_FILES = ["token.txt", "auth_token.txt"]

# 认证信息缓存
_auth_cache = {
    "cookies": None,
    "token": None,
    "last_refresh": 0
}

# 缓存有效期（秒）
CACHE_TTL = 300  # 5 分钟


def load_cookies(force_refresh: bool = False) -> Optional[List[Dict]]:
    """
    加载 Cookies，支持自动刷新
    
    Args:
        force_refresh: 是否强制刷新
    
    Returns:
        Cookies 列表
    """
    global _auth_cache
    
    # 检查缓存
    if not force_refresh and _auth_cache["cookies"] is not None:
        if time.time() - _auth_cache["last_refresh"] < CACHE_TTL:
            return _auth_cache["cookies"]
    
    # 尝试从文件加载
    if os.path.exists(COOKIES_FILE):
        try:
            with open(COOKIES_FILE, 'r', encoding='utf-8') as f:
                cookies = json.load(f)
                if cookies:
                    _auth_cache["cookies"] = cookies
                    _auth_cache["last_refresh"] = time.time()
                    return cookies
        except Exception as e:
            print(f"⚠️ 加载 Cookies 失败: {e}")
    
    # 尝试自动提取
    print("🔄 Cookies 不存在或已过期，尝试自动提取...")
    try:
        from auto_auth import extract_google_cookies, save_cookies
        cookies = extract_google_cookies()
        if cookies:
            save_cookies(cookies, COOKIES_FILE)
            _auth_cache["cookies"] = cookies
            _auth_cache["last_refresh"] = time.time()
            return cookies
    except Exception as e:
        print(f"❌ 自动提取 Cookies 失败: {e}")
    
    return None


def load_token(force_refresh: bool = False) -> Optional[str]:
    """
    加载 Token，支持自动刷新
    
    Args:
        force_refresh: 是否强制刷新
    
    Returns:
        Token 字符串
    """
    global _auth_cache
    
    # 检查缓存
    if not force_refresh and _auth_cache["token"] is not None:
        if time.time() - _auth_cache["last_refresh"] < CACHE_TTL:
            return _auth_cache["token"]
    
    # 尝试从文件加载
    for filename in TOKEN_FILES:
        if os.path.exists(filename):
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    token = f.read().strip()
                    if token and len(token) > 20:
                        _auth_cache["token"] = token
                        _auth_cache["last_refresh"] = time.time()
                        return token
            except Exception as e:
                print(f"⚠️ 读取 {filename} 失败: {e}")
    
    # Token 无法自动提取，需要手动更新
    print("❌ Token 不存在或无效")
    print("💡 请手动更新 token.txt:")
    print("   1. 访问 https://labs.google/fx/tools/flow")
    print("   2. 打开开发者工具 (F12) -> Network")
    print("   3. 找到任意 API 请求")
    print("   4. 复制 Authorization: Bearer 后面的 Token")
    print("   5. 保存到 token.txt")
    
    return None


def get_auth_data(force_refresh: bool = False) -> Tuple[Optional[str], Optional[List[Dict]]]:
    """
    获取完整的认证数据
    
    Args:
        force_refresh: 是否强制刷新
    
    Returns:
        (token, cookies)
    """
    token = load_token(force_refresh)
    cookies = load_cookies(force_refresh)
    
    return token, cookies


def check_auth_status() -> Dict[str, bool]:
    """
    检查认证状态
    
    Returns:
        {"token": bool, "cookies": bool, "valid": bool}
    """
    token, cookies = get_auth_data()
    
    return {
        "token": token is not None,
        "cookies": cookies is not None,
        "valid": token is not None and cookies is not None
    }


def refresh_auth() -> bool:
    """
    强制刷新认证信息
    
    Returns:
        是否成功
    """
    print("🔄 正在刷新认证信息...")
    
    token, cookies = get_auth_data(force_refresh=True)
    
    if token and cookies:
        print("✅ 认证信息刷新成功")
        return True
    else:
        print("❌ 认证信息刷新失败")
        return False


def auto_refresh_if_needed() -> bool:
    """
    如果需要，自动刷新认证信息
    
    Returns:
        认证是否有效
    """
    status = check_auth_status()
    
    if status["valid"]:
        return True
    
    # 尝试刷新
    print("⚠️ 检测到认证信息无效，尝试自动刷新...")
    return refresh_auth()
