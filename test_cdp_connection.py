#!/usr/bin/env python3
"""
测试 CDP 连接
验证 Python 是否能成功连接到 Electron 的 remote debugging 端口

使用方法:
1. 先启动 Electron 应用: cd electron-app && npm start
2. 然后运行此脚本: python test_cdp_connection.py
"""

import asyncio
import sys
import os
from playwright.async_api import async_playwright


async def test_cdp_connection():
    """测试 CDP 连接"""
    
    cdp_url = os.environ.get("ELECTRON_CDP_URL", "http://localhost:9222")
    
    print("=" * 60)
    print("🧪 CDP Connection Test")
    print("=" * 60)
    print(f"\n📡 Attempting to connect to: {cdp_url}\n")
    
    try:
        # Step 1: 启动 Playwright
        print("1️⃣ Starting Playwright...")
        playwright = await async_playwright().start()
        print("   ✅ Playwright started\n")
        
        # Step 2: 连接到 CDP 端口
        print("2️⃣ Connecting to CDP endpoint...")
        browser = await playwright.chromium.connect_over_cdp(cdp_url)
        print(f"   ✅ Connected to browser\n")
        
        # Step 3: 检查 contexts
        print("3️⃣ Checking browser contexts...")
        contexts = browser.contexts
        print(f"   ✅ Found {len(contexts)} context(s)\n")
        
        if not contexts:
            print("   ⚠️  No contexts found. Creating a new one...")
            context = await browser.new_context()
            print("   ✅ New context created\n")
        else:
            context = contexts[0]
            print(f"   ✅ Using existing context\n")
        
        # Step 4: 获取现有页面或创建新页面
        print("4️⃣ Getting or creating a page...")
        pages = context.pages
        
        if pages:
            page = pages[0]
            print(f"   ✅ Using existing page: {page.url}\n")
        else:
            page = await context.new_page()
            print("   ✅ New page created\n")
        
        # Step 5: 测试导航
        print("5️⃣ Testing navigation...")
        test_url = "https://example.com"
        print(f"   🌐 Navigating to {test_url}...")
        
        await page.goto(test_url, wait_until='domcontentloaded')
        title = await page.title()
        
        print(f"   ✅ Page loaded successfully!")
        print(f"   📄 Title: {title}\n")
        
        # Step 6: 测试页面交互
        print("6️⃣ Testing page interaction...")
        content = await page.evaluate('''() => {
            return document.body.innerText.slice(0, 100);
        }''')
        
        print(f"   ✅ Successfully evaluated JavaScript")
        print(f"   📝 Content preview: {content[:50]}...\n")
        
        # Step 7: 清理
        print("7️⃣ Cleaning up...")
        await page.close()
        print("   ✅ Page closed")
        
        # 注意: 不关闭 browser 和 context,因为它们属于 Electron
        # await context.close()  # ❌ 不要关闭
        # await browser.close()  # ❌ 不要关闭
        
        await playwright.stop()
        print("   ✅ Playwright stopped\n")
        
        # Success!
        print("=" * 60)
        print("🎉 All tests passed!")
        print("=" * 60)
        print("\n✅ CDP connection is working correctly.")
        print("✅ You can now start the unified agent server.\n")
        
        return True
        
    except Exception as e:
        print("\n" + "=" * 60)
        print("❌ Test Failed")
        print("=" * 60)
        print(f"\n🔴 Error: {e}\n")
        
        print("Troubleshooting:")
        print("1. Make sure Electron is running:")
        print("   cd electron-app && npm start")
        print()
        print("2. Check if CDP port is accessible:")
        print(f"   curl {cdp_url}/json/version")
        print("   (Should return browser version info)")
        print()
        print("3. Check if port 9222 is in use:")
        print("   lsof -i :9222")
        print()
        print("4. Check Electron logs for errors")
        print()
        
        import traceback
        print("Full error traceback:")
        traceback.print_exc()
        
        return False


async def test_stdin_communication():
    """测试 stdin 通信机制"""
    
    print("\n" + "=" * 60)
    print("🧪 stdin Communication Test")
    print("=" * 60)
    print("\n📨 Testing JSON task parsing...\n")
    
    import json
    
    # 测试 JSON 序列化
    test_task = {
        "task": "Go to https://example.com and get the title"
    }
    
    print(f"1️⃣ Test task object:")
    print(f"   {test_task}\n")
    
    print(f"2️⃣ Serializing to JSON:")
    task_json = json.dumps(test_task) + '\n'
    print(f"   {task_json}")
    
    print(f"3️⃣ Parsing back:")
    parsed = json.loads(task_json)
    print(f"   ✅ Parsed: {parsed}\n")
    
    print("✅ stdin communication format is correct\n")


def test_environment():
    """测试环境配置"""
    
    print("\n" + "=" * 60)
    print("🧪 Environment Test")
    print("=" * 60)
    print("\n🔍 Checking environment variables...\n")
    
    # Check API keys
    has_openai = bool(os.getenv("OPENAI_API_KEY"))
    has_gemini = bool(os.getenv("GEMINI_API_KEY"))
    
    print(f"OpenAI API Key: {'✅ Found' if has_openai else '❌ Not found'}")
    print(f"Gemini API Key: {'✅ Found' if has_gemini else '❌ Not found'}")
    
    if not has_openai and not has_gemini:
        print("\n⚠️  Warning: No API key found!")
        print("   Please create a .env file with:")
        print("   OPENAI_API_KEY=sk-... or GEMINI_API_KEY=...\n")
    else:
        print("\n✅ At least one API key is configured\n")
    
    # Check Python version
    print(f"Python version: {sys.version}")
    
    # Check Playwright
    try:
        import playwright
        print(f"Playwright: ✅ Installed (version {playwright.__version__})")
    except ImportError:
        print("Playwright: ❌ Not installed")
        print("   Run: uv pip install playwright && playwright install chromium")
    
    print()


async def main():
    """运行所有测试"""
    
    print("\n" + "=" * 60)
    print("🚀 CDP Connection Test Suite")
    print("=" * 60)
    print()
    print("This script will test if Python can connect to")
    print("Electron's remote debugging port.")
    print()
    print("Prerequisites:")
    print("1. Electron app must be running")
    print("2. Remote debugging port (9222) must be enabled")
    print()
    
    # Test 1: Environment
    test_environment()
    
    # Test 2: stdin communication
    await test_stdin_communication()
    
    # Test 3: CDP connection (main test)
    print("\n⚠️  IMPORTANT: Make sure Electron is running before proceeding!")
    print("   (In another terminal: cd electron-app && npm start)\n")
    
    try:
        input("Press Enter to start CDP connection test (or Ctrl+C to cancel)...")
    except KeyboardInterrupt:
        print("\n\n👋 Test cancelled by user.\n")
        return
    
    success = await test_cdp_connection()
    
    if success:
        print("\n🎊 All systems ready!")
        print("\nNext steps:")
        print("1. If you haven't already, keep Electron running")
        print("2. Start the unified agent server:")
        print("   ELECTRON_CDP_URL=http://localhost:9222 uv run python agent_server_unified.py")
        print()
    else:
        print("\n😔 Tests failed. Please check the troubleshooting steps above.")
        sys.exit(1)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 Test interrupted by user.\n")
        sys.exit(0)
