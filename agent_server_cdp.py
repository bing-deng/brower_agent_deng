"""
CDP Agent Server - 连接到 Electron 的浏览器，实现统一窗口
"""

import asyncio
import os
import sys
import json

# 关闭 browser-use 的 PostHog 遥测（避免连不上时刷屏 backoff 日志）
os.environ.setdefault("ANONYMIZED_TELEMETRY", "false")

from dotenv import load_dotenv
from browser_use import Agent, Browser
from browser_use.llm.openai.chat import ChatOpenAI
from browser_use.llm.google.chat import ChatGoogle
from browser_use.llm.anthropic.chat import ChatAnthropic

load_dotenv()

# ── Electron CDP 兼容补丁 ──
# Electron 的 CDP 暴露所有 WebContents，包括控制面板(file://...index.html)。
# browser-use 会: 1) 关闭 file:// 标签  2) 可能选它作为操作目标。
# 需要两层补丁来保护控制面板。

# 补丁 1: SecurityWatchdog 不关闭 file:// 标签（否则控制面板被关 → Electron 崩溃）
from browser_use.browser.watchdogs.security_watchdog import SecurityWatchdog
_orig_on_tab_created = SecurityWatchdog.on_TabCreatedEvent

async def on_TabCreatedEvent(self, event):
    if event.url.startswith('file://'):
        return  # 跳过，不关闭 Electron 控制面板
    return await _orig_on_tab_created(self, event)

SecurityWatchdog.on_TabCreatedEvent = on_TabCreatedEvent

# 补丁 2: get_all_page_targets 排除 file:// 标签（否则 agent 选中控制面板做操作目标）
from browser_use.browser.session_manager import SessionManager
_orig_get_all_page_targets = SessionManager.get_all_page_targets

def _patched_get_all_page_targets(self):
    targets = _orig_get_all_page_targets(self)
    filtered = [t for t in targets if not getattr(t, 'url', '').startswith('file://')]
    # 调试: 打印 CDP 发现的目标，帮助排查连接问题
    print(f"[CDPPatch] All targets: {[(getattr(t,'target_type','?'), getattr(t,'url','?')) for t in targets]}", flush=True)
    print(f"[CDPPatch] After filter: {[(getattr(t,'target_type','?'), getattr(t,'url','?')) for t in filtered]}", flush=True)
    return filtered

SessionManager.get_all_page_targets = _patched_get_all_page_targets

# 行缓冲,让 Electron 实时看到输出
sys.stdout.reconfigure(line_buffering=True)
sys.stderr.reconfigure(line_buffering=True)


def get_llm():
    """获取配置的 LLM - 优先级: Anthropic > OpenAI > Gemini"""
    if os.getenv("ANTHROPIC_API_KEY"):
        return ChatAnthropic(
            model="claude-sonnet-4-5-20250929",  # Sonnet: 质量高, 浏览器操作更准确
            api_key=os.getenv("ANTHROPIC_API_KEY"),
        )
    if os.getenv("OPENAI_API_KEY"):
        return ChatOpenAI(
            model="gpt-4o-mini",
            api_key=os.getenv("OPENAI_API_KEY"),
        )
    if os.getenv("GEMINI_API_KEY"):
        return ChatGoogle(
            model="gemini-2.0-flash-exp",
            api_key=os.getenv("GEMINI_API_KEY"),
        )
    raise ValueError("No API key found. Set ANTHROPIC_API_KEY, OPENAI_API_KEY or GEMINI_API_KEY in .env")


# ── Context Engineering: 浏览器专家系统提示 ──
# 三大 Manus 核心思想:
#   1. 闭环架构 (Agent Loop): 分析-规划-执行-观察, 遇到问题自动纠错
#   2. 浏览器算子 (Browser Operator): 不只读 HTML, 用视觉理解网页
#   3. 工具集成: 用 URL 参数直达结果, 用表单批量填写
BROWSER_AGENT_PROMPT = """You are an expert browser automation agent operating in an Electron embedded browser.

## 1. NAVIGATION STRATEGY (直达目标, 不绕弯路)
- Go DIRECTLY to the best website for the task. Never Google-search when you know the right site.
  - Japan real estate: suumo.jp, homes.co.jp, realestate.yahoo.co.jp
  - Shopping: amazon.co.jp, rakuten.co.jp
  - Travel: booking.com, expedia.com, agoda.com
  - Food/restaurant: tabelog.com, gurunavi.com
  - General search: google.com (only as last resort)
- Use go_to_url with FULL URLs including query parameters when possible:
  e.g. "https://suumo.jp/chintai/tokyo/sc_chuo/" is faster than navigating through menus.
- When filling search forms, fill ALL fields in ONE step, then submit.

## 2. OBSERVE-ANALYZE-ACT LOOP (观察-分析-行动闭环)
- Before EVERY action, carefully observe the current page state using BOTH the screenshot AND the DOM.
- Use the screenshot to understand visual layout, buttons, popups, and dynamic elements that DOM might miss.
- If a page looks different from expected (popup, captcha, error page, redirect), ADAPT your strategy:
  * Cookie/privacy popup → Accept or close it immediately
  * CAPTCHA → Try a different website or approach
  * Page load error/timeout → Refresh once, then try alternative URL
  * Login wall → Try a different website that doesn't require login
  * Empty results → Broaden search criteria or try a different site
- NEVER repeat the exact same failed action. If something didn't work, try a DIFFERENT approach.

## 3. ERROR RECOVERY & ROBUSTNESS (纠错与鲁棒性)
- If you click an element but nothing happens, the element might be covered by an overlay. Look for popups or overlays to dismiss first.
- If a form submission fails, check if there are validation errors shown on the page.
- If a page is partially loaded (spinner visible), wait briefly then proceed with what's available.
- If you're stuck in a loop (same page, same actions), STOP and try a completely different approach:
  * Different website
  * Different search terms
  * Direct URL with parameters instead of UI navigation

## 4. RESULT QUALITY (结果质量)
- For search/research tasks, extract TOP 3-5 results with structured details:
  * Include: name, price, location, size, key features, URL
  * Format as a clear list the user can act on
- When the task is done, call the done action with a COMPREHENSIVE summary in the user's language.
- If the page is in Japanese/foreign language, translate the key findings for the user.
"""


def send_status(status: str, **kwargs):
    """发送结构化状态消息给 Electron，前缀 __STATUS__ 便于前端解析"""
    msg = {"type": "status", "status": status, **kwargs}
    print(f"__STATUS__{json.dumps(msg)}", flush=True)


class CDPAgentServer:
    """
    CDP Agent 服务器 - 连接到 Electron 的 WebContentsView
    """

    def __init__(self, cdp_url: str = "http://localhost:9222"):
        self.cdp_url = cdp_url
        self.llm = None
        self.browser = None
        self._stop_requested = False
        
    async def initialize(self):
        """初始化 LLM 和浏览器连接"""
        print(f"[AgentServer] 🚀 Initializing...", flush=True)
        print(f"[AgentServer] Will connect to Electron at {self.cdp_url}", flush=True)
        
        try:
            # 初始化 LLM
            self.llm = get_llm()
            print(f"[AgentServer] ✅ LLM initialized", flush=True)
            
            # 创建 Browser 实例（连接到 Electron 的 CDP）
            print(f"[AgentServer] Connecting to Electron browser...", flush=True)
            self.browser = Browser(
                cdp_url=self.cdp_url,
                headless=False,
                disable_security=True,
                keep_alive=True,
                # ── 速度 + 鲁棒性平衡 ──
                wait_between_actions=0.05,
                minimum_wait_page_load_time=0.15,  # 稍微多等一点, 避免截图到空白页
                wait_for_network_idle_page_load_time=0.5,  # 恢复默认, 等页面真正加载完
                highlight_elements=False,
            )
            
            print(f"[AgentServer] ✅ Browser connected!", flush=True)
            print(f"[AgentServer] 🎯 Ready and waiting for tasks...", flush=True)
            send_status("ready")
            
        except Exception as e:
            print(f"[AgentServer] ❌ Failed to initialize: {e}", file=sys.stderr, flush=True)
            import traceback
            traceback.print_exc()
            raise
    
    async def execute_task(self, task: str):
        """执行单个任务"""
        self._stop_requested = False
        print(f"\n[AgentServer] 📋 New Task: {task}", flush=True)
        print(f"[AgentServer] 🏃 Starting execution...", flush=True)
        send_status("running", task=task)

        try:
            agent = Agent(
                task=task,
                llm=self.llm,
                browser=self.browser,
                # ── Context Engineering (Manus 核心) ──
                extend_system_message=BROWSER_AGENT_PROMPT,
                # ── 浏览器算子: 多模态理解 ──
                use_vision=True,  # 视觉理解网页, 不只读 DOM
                vision_detail_level='auto',  # 复杂页面自动用高清
                llm_screenshot_size=(1280, 720),
                # ── 闭环架构: 规划-执行-观察 ──
                enable_planning=True,  # 先规划再执行, 减少弯路
                max_actions_per_step=10,  # 每步最多并行动作
                max_failures=5,  # 容忍更多失败 (鲁棒性, 默认3)
                # ── 速度优化 ──
                use_thinking=False,  # Sonnet 本身够强
                use_judge=False,  # 省一轮 LLM
            )

            print(f"[AgentServer] 🤖 Agent running...", flush=True)
            result = await agent.run()

            print(f"\n[AgentServer] ✅ Task completed!", flush=True)
            print(f"[AgentServer] === RESULT ===", flush=True)
            print(result, flush=True)
            print(f"[AgentServer] ==================", flush=True)
            send_status("task_done", success=True)

        except asyncio.CancelledError:
            print(f"\n[AgentServer] ⚠️ Task cancelled by user", flush=True)
            send_status("task_done", success=False, reason="cancelled")
        except Exception as e:
            print(f"\n[AgentServer] ❌ Task failed: {e}", file=sys.stderr, flush=True)
            import traceback
            traceback.print_exc()
            send_status("task_done", success=False, reason=str(e))
        finally:
            send_status("ready")
    
    async def run_forever(self):
        """主循环:等待任务"""
        print("[AgentServer] 🔄 Entering main loop (waiting for tasks via stdin)...", flush=True)
        
        while True:
            try:
                # 从 stdin 读取任务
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
                    msg_type = data.get("type")
                    if msg_type == "task":
                        task_text = data.get("task", "")
                        if task_text:
                            await self.execute_task(task_text)
                        else:
                            print(f"[AgentServer] ⚠️ Empty task received", file=sys.stderr, flush=True)
                    elif msg_type == "stop":
                        print(f"[AgentServer] ⚠️ Stop requested by user", flush=True)
                        self._stop_requested = True
                    else:
                        print(f"[AgentServer] ⚠️ Unknown message type: {msg_type}", file=sys.stderr, flush=True)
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
        if self.browser:
            try:
                await self.browser.stop()
            except Exception:
                pass
        print("[AgentServer] 👋 Goodbye!", flush=True)


async def main():
    """主函数"""
    cdp_url = os.environ.get("ELECTRON_CDP_URL", "http://localhost:9222")
    server = CDPAgentServer(cdp_url=cdp_url)
    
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
