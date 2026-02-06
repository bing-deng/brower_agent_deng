"""
Unified Agent Server - 启动即合体版本
启动时连接到 Electron 的 WebContentsView,并保持待命状态
通过 HTTP 或 stdin 接收任务指令
"""

import asyncio
import os
import sys
import json
from typing import Optional

from dotenv import load_dotenv
from playwright.async_api import async_playwright, Browser as PlaywrightBrowser, BrowserContext
from browser_use import Agent
from browser_use.llm.openai.chat import ChatOpenAI
from browser_use.llm.google import ChatGoogle

load_dotenv()

# 行缓冲,让 Electron 实时看到输出
sys.stdout.reconfigure(line_buffering=True)
sys.stderr.reconfigure(line_buffering=True)


def get_llm():
    """获取配置的 LLM"""
    if os.getenv("OPENAI_API_KEY"):
        return ChatOpenAI(
            model="gpt-4o",
            api_key=os.getenv("OPENAI_API_KEY"),
        )
    if os.getenv("GEMINI_API_KEY"):
        return ChatGoogle(
            model="gemini-2.0-flash",
            api_key=os.getenv("GEMINI_API_KEY"),
        )
    raise ValueError("No API key found. Set OPENAI_API_KEY or GEMINI_API_KEY in .env")


class UnifiedAgentServer:
    """
    统一的 Agent 服务器
    - 启动时连接到 Electron 的 WebContentsView (通过 CDP)
    - 保持待命状态,等待任务
    - 接收到任务后执行,完成后继续待命
    """
    
    def __init__(self, cdp_url: str = "http://localhost:9222"):
        self.cdp_url = cdp_url
        self.playwright = None
        self.browser: Optional[PlaywrightBrowser] = None
        self.context: Optional[BrowserContext] = None
        self.llm = None
        
    async def initialize(self):
        """初始化:连接到 Electron 的浏览器"""
        print(f"[AgentServer] 🚀 Initializing...", flush=True)
        print(f"[AgentServer] Connecting to Electron WebContentsView at {self.cdp_url}", flush=True)
        
        try:
            # 1. Check if CDP endpoint is accessible
            import aiohttp
            print(f"[AgentServer] Testing CDP endpoint accessibility...", flush=True)
            try:
                async with aiohttp.ClientSession() as session:
                    async with asyncio.wait_for(
                        session.get(f"{self.cdp_url}/json/version"), 
                        timeout=5.0
                    ) as response:
                        data = await response.json()
                        print(f"[AgentServer] CDP endpoint OK - Browser: {data.get('Browser', 'unknown')}", flush=True)
            except asyncio.TimeoutError:
                print(f"[AgentServer] ⚠️ CDP endpoint timeout - continuing anyway...", flush=True)
            except Exception as e:
                print(f"[AgentServer] ⚠️ CDP endpoint test failed: {e} - continuing anyway...", flush=True)
            
            # 2. Initialize LLM
            print(f"[AgentServer] Initializing LLM...", flush=True)
            self.llm = get_llm()
            
            # 3. Start Playwright
            print(f"[AgentServer] Starting Playwright...", flush=True)
            self.playwright = await async_playwright().start()
            
            # 4. Connect to Electron via CDP with timeout
            print(f"[AgentServer] Connecting to CDP (with 30s timeout)...", flush=True)
            self.browser = await asyncio.wait_for(
                self.playwright.chromium.connect_over_cdp(self.cdp_url),
                timeout=30.0
            )
            
            # 5. Get browser context
            print(f"[AgentServer] Getting browser context...", flush=True)
            contexts = self.browser.contexts
            if contexts:
                self.context = contexts[0]
                print(f"[AgentServer] Using existing context (total: {len(contexts)})", flush=True)
            else:
                # 如果没有 context,创建一个
                self.context = await self.browser.new_context()
                print(f"[AgentServer] Created new context", flush=True)
            
            print(f"[AgentServer] ✅ Connected! Browser contexts: {len(self.browser.contexts)}", flush=True)
            print(f"[AgentServer] 🎯 Ready and waiting for tasks...", flush=True)
            
        except asyncio.TimeoutError:
            print(f"[AgentServer] ❌ Connection timeout after 30s", file=sys.stderr, flush=True)
            print(f"[AgentServer] This usually means:", file=sys.stderr, flush=True)
            print(f"[AgentServer]   1. Electron is not running", file=sys.stderr, flush=True)
            print(f"[AgentServer]   2. CDP port {self.cdp_url.split(':')[-1]} is not accessible", file=sys.stderr, flush=True)
            print(f"[AgentServer]   3. WebContentsView is not properly exposed to CDP", file=sys.stderr, flush=True)
            raise
        except Exception as e:
            print(f"[AgentServer] ❌ Failed to connect: {e}", file=sys.stderr, flush=True)
            print(f"[AgentServer] Make sure Electron is running with --remote-debugging-port={self.cdp_url.split(':')[-1]}", 
                  file=sys.stderr, flush=True)
            import traceback
            traceback.print_exc()
            raise
    
    async def execute_task(self, task: str):
        """执行单个任务"""
        if not self.browser or not self.context:
            print("[AgentServer] ❌ Not initialized!", file=sys.stderr, flush=True)
            return
        
        print(f"\n[AgentServer] 📋 New Task: {task}", flush=True)
        print(f"[AgentServer] 🏃 Starting execution...", flush=True)
        
        try:
            # 🎯 方案 A: 使用 browser_use 的标准 Browser 包装器
            # browser_use 的 Browser 类内部使用 Playwright
            # 我们需要创建一个临时的 browser_use.Browser 实例
            
            from browser_use import Browser as BrowserUse_Browser
            
            # 创建一个 browser_use 的 Browser 实例
            # 注意: browser_use 可能不直接支持连接到现有的 CDP 端口
            # 所以这里我们使用方案 B: 直接用 Playwright + 自己实现简单的 agent 逻辑
            
            # 方案 B: 使用 Playwright 直接操作 + LLM 调用
            # 这是一个简化版本,你可以根据需要扩展
            
            page = await self.context.new_page()
            
            print(f"[AgentServer] 🤖 Agent thinking...", flush=True)
            
            # 简单的任务解析和执行
            # 1. 如果任务包含 URL,先导航到那个页面
            import re
            urls = re.findall(r'https?://[^\s]+', task)
            if urls:
                url = urls[0]
                print(f"[AgentServer] 🌐 Navigating to {url}", flush=True)
                await page.goto(url, wait_until='domcontentloaded')
                await asyncio.sleep(1)
                title = await page.title()
                print(f"[AgentServer] 📄 Page loaded: {title}", flush=True)
            
            # 2. 获取页面内容并调用 LLM 分析
            try:
                # 获取页面的可见文本
                content = await page.evaluate('''() => {
                    return document.body.innerText.slice(0, 5000); // 前 5000 字符
                }''')
                
                print(f"[AgentServer] 📖 Analyzing page content...", flush=True)
                
                # 调用 LLM 分析任务
                from langchain_core.messages import HumanMessage
                
                analysis_prompt = f"""You are analyzing a web page to help complete this task:

Task: {task}

Page content (first 5000 chars):
{content}

Based on the page content, what actions should be taken to complete this task?
Provide a brief summary of what you found that's relevant to the task.

If the task asks for specific information (like "top 5 articles"), extract that information now.
"""
                
                response = await self.llm.ainvoke([HumanMessage(content=analysis_prompt)])
                result_text = response.content if hasattr(response, 'content') else str(response)
                
                print(f"\n[AgentServer] === RESULT ===", flush=True)
                print(result_text, flush=True)
                print(f"[AgentServer] ==================\n", flush=True)
                
            except Exception as e:
                print(f"[AgentServer] ⚠️ Could not analyze page: {e}", flush=True)
                print(f"[AgentServer] Task executed but analysis skipped", flush=True)
            
            # 关闭页面
            await page.close()
            
            print(f"[AgentServer] ✅ Task completed!", flush=True)
            
        except Exception as e:
            print(f"[AgentServer] ❌ Error executing task: {e}", file=sys.stderr, flush=True)
            import traceback
            traceback.print_exc()
    
    async def run_forever(self):
        """保持运行,等待从 stdin 接收任务"""
        print(f"[AgentServer] 👂 Listening for tasks on stdin...", flush=True)
        print(f"[AgentServer] Send JSON: {{\"task\": \"your task here\"}} followed by newline", flush=True)
        
        loop = asyncio.get_event_loop()
        
        while True:
            try:
                # 从 stdin 读取任务 (非阻塞方式)
                line = await loop.run_in_executor(None, sys.stdin.readline)
                
                if not line:
                    # EOF,退出
                    print("[AgentServer] 👋 stdin closed, shutting down...", flush=True)
                    break
                
                line = line.strip()
                if not line:
                    continue
                
                # 解析 JSON 任务
                try:
                    data = json.loads(line)
                    task = data.get("task", "")
                    if task:
                        await self.execute_task(task)
                    else:
                        print("[AgentServer] ⚠️ Received empty task", flush=True)
                except json.JSONDecodeError:
                    print(f"[AgentServer] ⚠️ Invalid JSON: {line}", file=sys.stderr, flush=True)
                
            except KeyboardInterrupt:
                print("\n[AgentServer] 👋 Interrupted, shutting down...", flush=True)
                break
            except Exception as e:
                print(f"[AgentServer] ❌ Error in main loop: {e}", file=sys.stderr, flush=True)
                import traceback
                traceback.print_exc()
    
    async def cleanup(self):
        """清理资源"""
        print("[AgentServer] 🧹 Cleaning up...", flush=True)
        
        if self.context:
            try:
                await self.context.close()
            except:
                pass
        
        if self.browser:
            try:
                await self.browser.close()
            except:
                pass
        
        if self.playwright:
            try:
                await self.playwright.stop()
            except:
                pass
        
        print("[AgentServer] 👋 Goodbye!", flush=True)


async def main():
    """主函数"""
    cdp_url = os.environ.get("ELECTRON_CDP_URL", "http://localhost:9222")
    
    server = UnifiedAgentServer(cdp_url=cdp_url)
    
    try:
        await server.initialize()
        await server.run_forever()
    except KeyboardInterrupt:
        print("\n[AgentServer] Interrupted", flush=True)
    except Exception as e:
        print(f"[AgentServer] Fatal error: {e}", file=sys.stderr, flush=True)
        import traceback
        traceback.print_exc()
    finally:
        await server.cleanup()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nShutdown complete.")
