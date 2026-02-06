"""
Simplified Agent Server - Uses browser-use's standard browser (no CDP connection needed)
"""

import asyncio
import os
import sys
import json
from typing import Optional

from dotenv import load_dotenv
from browser_use import Agent
from browser_use.llm.openai.chat import ChatOpenAI
from browser_use.llm.google.chat import ChatGoogle

load_dotenv()

# 行缓冲,让 Electron 实时看到输出
sys.stdout.reconfigure(line_buffering=True)
sys.stderr.reconfigure(line_buffering=True)


def get_llm():
    """获取配置的 LLM - 使用 browser_use 的 LLM 包装器"""
    if os.getenv("OPENAI_API_KEY"):
        return ChatOpenAI(
            model="gpt-4o",
            api_key=os.getenv("OPENAI_API_KEY"),
        )
    if os.getenv("GEMINI_API_KEY"):
        return ChatGoogle(
            model="gemini-2.0-flash-exp",
            api_key=os.getenv("GEMINI_API_KEY"),
        )
    raise ValueError("No API key found. Set OPENAI_API_KEY or GEMINI_API_KEY in .env")


class SimpleAgentServer:
    """
    简化的 Agent 服务器
    - 使用 browser-use 的标准浏览器(自动管理)
    - 等待任务并执行
    """
    
    def __init__(self):
        self.llm = None
        self.browser = None
        
    async def initialize(self):
        """初始化 LLM"""
        print(f"[AgentServer] 🚀 Initializing...", flush=True)
        
        try:
            self.llm = get_llm()
            print(f"[AgentServer] ✅ LLM initialized", flush=True)
            print(f"[AgentServer] 🎯 Ready and waiting for tasks...", flush=True)
            
        except Exception as e:
            print(f"[AgentServer] ❌ Failed to initialize: {e}", file=sys.stderr, flush=True)
            raise
    
    async def execute_task(self, task: str):
        """执行单个任务"""
        print(f"\n[AgentServer] 📋 New Task: {task}", flush=True)
        print(f"[AgentServer] 🏃 Starting execution...", flush=True)
        
        try:
            # 使用 browser-use 的标准模式
            agent = Agent(
                task=task,
                llm=self.llm,
            )
            
            print(f"[AgentServer] 🤖 Agent running...", flush=True)
            
            # 执行任务
            result = await agent.run()
            
            print(f"\n[AgentServer] ✅ Task completed!", flush=True)
            print(f"[AgentServer] === RESULT ===", flush=True)
            print(result, flush=True)
            print(f"[AgentServer] ==================", flush=True)
            
        except Exception as e:
            print(f"\n[AgentServer] ❌ Task failed: {e}", file=sys.stderr, flush=True)
            import traceback
            traceback.print_exc()
    
    async def run_forever(self):
        """主循环:等待任务"""
        print("[AgentServer] 🔄 Entering main loop (waiting for tasks via stdin)...", flush=True)
        
        while True:
            try:
                # 从 stdin 读取任务 (Electron 会通过 stdin 发送 JSON)
                line = await asyncio.get_event_loop().run_in_executor(None, sys.stdin.readline)
                
                if not line:
                    # EOF - Electron 关闭了 stdin
                    print("[AgentServer] EOF received, shutting down...", flush=True)
                    break
                
                line = line.strip()
                if not line:
                    continue
                
                try:
                    data = json.loads(line)
                    if data.get("type") == "task":
                        task_text = data.get("task", "")
                        if task_text:
                            await self.execute_task(task_text)
                        else:
                            print(f"[AgentServer] ⚠️ Empty task received", file=sys.stderr, flush=True)
                    else:
                        print(f"[AgentServer] ⚠️ Unknown message type: {data.get('type')}", file=sys.stderr, flush=True)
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
        print("[AgentServer] 👋 Goodbye!", flush=True)


async def main():
    """主函数"""
    server = SimpleAgentServer()
    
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
