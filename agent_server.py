"""
Agent server - launched by Electron via child_process.
Launches its own browser window (not embedded in Electron).
Reads task from AGENT_TASK environment variable.
"""

import asyncio
import os
import sys

from dotenv import load_dotenv
from browser_use import Agent, Browser, BrowserProfile
from browser_use.llm.openai.chat import ChatOpenAI
from browser_use.llm.google import ChatGoogle

load_dotenv()

sys.stdout.reconfigure(line_buffering=True)
sys.stderr.reconfigure(line_buffering=True)


def get_llm():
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


async def main():
    task = os.environ.get("AGENT_TASK", "")
    if not task:
        print("[Agent] ERROR: No AGENT_TASK provided", file=sys.stderr)
        sys.exit(1)

    print(f"[Agent] Task: {task}")
    print("[Agent] Launching browser...")

    llm = get_llm()

    # Launch a standalone browser window (visible to user alongside Electron)
    browser = Browser(headless=False)

    agent = Agent(
        task=task,
        llm=llm,
        browser=browser,
    )

    print("[Agent] Running...")
    result = await agent.run()

    final = result.final_result() if hasattr(result, 'final_result') else str(result)
    print(f"\n[Agent] === RESULT ===\n{final}")

    await browser.stop()
    print("[Agent] Done.")


if __name__ == "__main__":
    asyncio.run(main())
