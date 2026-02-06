import asyncio
import os

from dotenv import load_dotenv
from browser_use import Agent, Browser
from browser_use.llm.openai.chat import ChatOpenAI
from browser_use.llm.google import ChatGoogle

from utils.browser_setup import get_browser_config

load_dotenv()


def get_llm():
    """Pick the LLM based on which API key is available."""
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
    llm = get_llm()
    browser = Browser(browser_profile=get_browser_config(headless=False))

    agent = Agent(
        task=(
            "Go to https://news.ycombinator.com and find the top 5 articles "
            "related to 'AI'. For each article, extract its title and link. "
            "Return the results as a numbered list."
        ),
        llm=llm,
        browser=browser,
    )

    result = await agent.run()
    print("\n===== Results =====")
    print(result)

    await browser.stop()


if __name__ == "__main__":
    asyncio.run(main())
