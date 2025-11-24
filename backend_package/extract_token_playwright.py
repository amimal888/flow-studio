#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用 Playwright 自动提取 Token
通过注入 Cookies 打开页面，从 Network 请求中提取 Token
"""

import asyncio
import json
import os
from typing import Optional, List, Dict
from playwright.async_api import async_playwright

async def extract_token_with_playwright(cookies: List[Dict], project_id: str = "5fe1fc85-fe1f-4c55-971c-fa9ef0a46715") -> Optional[str]:
    """
    使用 Playwright 自动提取 Token
    
    Args:
        cookies: Cookies 列表
        project_id: 项目 ID
    
    Returns:
        Token 字符串
    """
    print("\n🌐 使用 Playwright 自动提取 Token...")
    
    token = None
    captured_token = []
    
    async with async_playwright() as p:
        # 启动浏览器（无头模式）
        browser = await p.chromium.launch(headless=True)
        
        # 创建浏览器上下文
        context = await browser.new_context(
            user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
        )
        
        # 注入 Cookies
        print("🍪 正在注入 Cookies...")
        
        # 转换 Cookies 格式
        playwright_cookies = []
        for cookie in cookies:
            playwright_cookie = {
                'name': cookie['name'],
                'value': cookie['value'],
                'domain': cookie.get('domain', '.google.com'),
                'path': cookie.get('path', '/'),
            }
            
            # 添加可选字段
            if 'expires' in cookie and cookie['expires']:
                playwright_cookie['expires'] = cookie['expires']
            if 'secure' in cookie:
                playwright_cookie['secure'] = cookie['secure']
            if 'httpOnly' in cookie:
                playwright_cookie['httpOnly'] = cookie['httpOnly']
            
            playwright_cookies.append(playwright_cookie)
        
        await context.add_cookies(playwright_cookies)
        print(f"✅ 已注入 {len(playwright_cookies)} 个 Cookies")
        
        # 创建页面
        page = await context.new_page()
        
        # 监听网络请求，捕获 Authorization 头
        async def handle_request(request):
            auth_header = request.headers.get('authorization')
            if auth_header and auth_header.startswith('Bearer '):
                token_value = auth_header.replace('Bearer ', '')
                if token_value and len(token_value) > 50:
                    captured_token.append(token_value)
                    print(f"✅ 捕获到 Token: {token_value[:20]}...")
        
        page.on('request', handle_request)
        
        # 访问项目页面
        url = f"https://labs.google/fx/tools/flow/project/{project_id}"
        print(f"🔗 正在访问: {url}")
        
        try:
            # 等待页面加载
            await page.goto(url, wait_until='networkidle', timeout=30000)
            print("✅ 页面加载完成")
            
            # 等待一下，确保所有 API 请求都发出
            await page.wait_for_timeout(3000)
            
            # 如果捕获到 Token
            if captured_token:
                token = captured_token[0]  # 使用第一个捕获的 Token
                print(f"🎉 成功提取 Token!")
            else:
                print("⚠️ 未捕获到 Token")
                
                # 尝试从页面的 localStorage 或 sessionStorage 提取
                print("🔍 尝试从浏览器存储提取...")
                
                # 检查 localStorage
                local_storage = await page.evaluate("""
                    () => {
                        let data = {};
                        for (let i = 0; i < localStorage.length; i++) {
                            let key = localStorage.key(i);
                            data[key] = localStorage.getItem(key);
                        }
                        return data;
                    }
                """)
                
                # 搜索 Token
                for key, value in local_storage.items():
                    if 'token' in key.lower() and value and len(str(value)) > 50:
                        token = str(value)
                        print(f"✅ 从 localStorage 提取到 Token: {token[:20]}...")
                        break
                
                # 如果还是没有，检查 sessionStorage
                if not token:
                    session_storage = await page.evaluate("""
                        () => {
                            let data = {};
                            for (let i = 0; i < sessionStorage.length; i++) {
                                let key = sessionStorage.key(i);
                                data[key] = sessionStorage.getItem(key);
                            }
                            return data;
                        }
                    """)
                    
                    for key, value in session_storage.items():
                        if 'token' in key.lower() and value and len(str(value)) > 50:
                            token = str(value)
                            print(f"✅ 从 sessionStorage 提取到 Token: {token[:20]}...")
                            break
            
        except Exception as e:
            print(f"❌ 页面访问失败: {e}")
        
        finally:
            await browser.close()
    
    return token


def run_playwright_extraction(cookies: List[Dict], project_id: str = "5fe1fc85-fe1f-4c55-971c-fa9ef0a46715") -> Optional[str]:
    """
    同步包装器，运行 Playwright 提取
    
    Args:
        cookies: Cookies 列表
        project_id: 项目 ID
    
    Returns:
        Token 字符串
    """
    return asyncio.run(extract_token_with_playwright(cookies, project_id))


if __name__ == "__main__":
    print("🔐 Playwright Token 自动提取工具")
    print("=" * 60)
    
    # 加载 Cookies
    if not os.path.exists("cookies.json"):
        print("❌ 未找到 cookies.json")
        print("💡 请先运行 auto_auth.py 提取 Cookies")
        exit(1)
    
    with open("cookies.json", 'r') as f:
        cookies = json.load(f)
    
    print(f"✅ 已加载 {len(cookies)} 个 Cookies")
    
    # 提取 Token
    token = run_playwright_extraction(cookies)
    
    if token:
        # 保存 Token
        with open("token.txt", 'w') as f:
            f.write(token)
        print(f"\n✅ Token 已保存到 token.txt")
        print(f"📊 Token 长度: {len(token)} 字符")
    else:
        print("\n❌ Token 提取失败")
