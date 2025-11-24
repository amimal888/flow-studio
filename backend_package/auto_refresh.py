#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完全自动化认证提取工具 v3.0
支持: Cookies (100% 自动) + Token (Playwright 自动提取)
"""

import os
import sys

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from auto_auth import (
    extract_google_cookies,
    extract_token_from_api,
    save_cookies,
    save_token,
    check_auth_validity
)

def auto_refresh_with_playwright(project_id: str = "5fe1fc85-fe1f-4c55-971c-fa9ef0a46715"):
    """
    使用 Playwright 完全自动化提取认证信息
    """
    print("\n🔄 正在自动刷新认证信息 (Playwright 模式)...")
    print("=" * 60)
    
    # 1. 提取 Cookies
    print("\n📍 步骤 1/2: 提取 Cookies")
    cookies = extract_google_cookies()
    if not cookies:
        print("❌ Cookies 提取失败")
        return False, False
    
    cookies_success = save_cookies(cookies)
    if not cookies_success:
        return False, False
    
    # 2. 尝试 API 方式提取 Token
    print("\n📍 步骤 2/2: 提取 Token")
    print("🔍 方法 1: API 提取...")
    token = extract_token_from_api(cookies, project_id)
    
    # 3. 如果 API 失败，使用 Playwright
    if not token:
        print("\n🔍 方法 2: Playwright 自动提取...")
        try:
            from extract_token_playwright import run_playwright_extraction
            token = run_playwright_extraction(cookies, project_id)
        except ImportError:
            print("⚠️ Playwright 未安装")
            print("💡 运行: pip install playwright && playwright install chromium")
            token = None
        except Exception as e:
            print(f"❌ Playwright 提取失败: {e}")
            token = None
    
    # 4. 保存 Token
    token_success = False
    if token:
        token_success = save_token(token)
    else:
        print("\n⚠️ 所有自动提取方法都失败了")
        print("💡 请手动更新 token.txt:")
        print("   1. 打开 Chrome 浏览器")
        print("   2. 访问 https://labs.google/fx/tools/flow")
        print("   3. 打开开发者工具 (F12) -> Network")
        print("   4. 找到任意 API 请求")
        print("   5. 复制 Authorization: Bearer 后面的 Token")
        print("   6. 保存到 token.txt")
    
    print("\n" + "=" * 60)
    print(f"📊 最终结果:")
    print(f"   Cookies: {'✅ 成功' if cookies_success else '❌ 失败'}")
    print(f"   Token:   {'✅ 成功' if token_success else '❌ 失败'}")
    
    return cookies_success, token_success


if __name__ == "__main__":
    print("🔐 Google 认证信息自动提取工具 v3.0")
    print("=" * 60)
    print("✨ 新功能: Playwright 自动提取 Token")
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
        
        cookies_ok, token_ok = auto_refresh_with_playwright(project_id)
        
        if cookies_ok and token_ok:
            print("\n🎉 认证信息刷新成功! 可以开始使用了")
        elif cookies_ok:
            print("\n⚠️ Cookies 刷新成功，但 Token 需要手动更新")
        else:
            print("\n❌ 认证信息刷新失败")
    else:
        print("已取消")
