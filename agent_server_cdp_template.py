"""
Agent Server with Electron WebContentsView CDP Integration

This is the recommended way to connect to the embedded browser in the
unified Electron window. Instead of launching an external Chrome process,
Python connects via Chrome DevTools Protocol (CDP) to the WebContentsView.

Installation:
  pip install pyppeteer  # or: pip install playwright

Environment Variables (set by Electron):
  ELECTRON_DEBUG_PORT=9222
  ELECTRON_WEB_CONTENTS_ID=<id>
"""

import os
import sys
import asyncio
import logging
from typing import Optional

# Try to import pyppeteer (recommended)
try:
    from pyppeteer import connect, launch
    PYPPETEER_AVAILABLE = True
except ImportError:
    PYPPETEER_AVAILABLE = False
    print("Warning: pyppeteer not installed. Install with: pip install pyppeteer", file=sys.stderr)

logging.basicConfig(
    level=logging.INFO,
    format='[%(name)s] %(message)s'
)
logger = logging.getLogger('Agent')


class ElectronBrowserClient:
    """Client for connecting to Electron's embedded WebContentsView via CDP."""

    def __init__(self):
        self.debug_port = os.getenv('ELECTRON_DEBUG_PORT', '9222')
        self.web_contents_id = os.getenv('ELECTRON_WEB_CONTENTS_ID', '')
        self.browser = None
        self.page = None
        self.is_electron_mode = bool(self.web_contents_id)

    async def connect(self) -> bool:
        """
        Connect to the embedded browser in Electron window.
        Returns True if successful, False if should fall back to standalone mode.
        """
        if not self.is_electron_mode:
            logger.warning("[Agent] Electron mode disabled (no ELECTRON_WEB_CONTENTS_ID)")
            return False

        if not PYPPETEER_AVAILABLE:
            logger.warning("[Agent] pyppeteer not available, fallback to standalone Chrome")
            return False

        try:
            logger.info(f"[Agent] Connecting to Electron browser on port {self.debug_port}...")
            
            # Connect to the Electron WebContentsView via CDP
            self.browser = await connect({
                'browserWSEndpoint': f'ws://localhost:{self.debug_port}'
            })
            
            # Get or create a page
            pages = await self.browser.pages()
            self.page = pages[0] if pages else await self.browser.newPage()
            
            logger.info(f"[Agent] ✓ Successfully connected to Electron browser")
            return True

        except Exception as e:
            logger.error(f"[Agent] Failed to connect to Electron: {e}")
            logger.info("[Agent] Falling back to standalone Chrome mode...")
            return False

    async def fallback_to_standalone(self):
        """
        Fallback to launching a standalone Chrome process (old behavior).
        Only used if Electron mode fails.
        """
        if not PYPPETEER_AVAILABLE:
            raise RuntimeError("pyppeteer not available and Electron mode failed")

        logger.info("[Agent] Launching standalone Chrome...")
        self.browser = await launch({
            'headless': False,
            'args': ['--disable-blink-features=AutomationControlled']
        })
        self.page = await self.browser.newPage()
        logger.info("[Agent] ✓ Standalone Chrome ready")

    async def navigate(self, url: str):
        """Navigate to a URL."""
        if not self.page:
            raise RuntimeError("Browser not initialized")
        
        logger.info(f"[Agent] Navigating to: {url}")
        await self.page.goto(url, {'waitUntil': 'networkidle2'})

    async def execute_script(self, script: str) -> any:
        """Execute JavaScript in the page."""
        if not self.page:
            raise RuntimeError("Browser not initialized")
        
        return await self.page.evaluate(script)

    async def get_page_content(self) -> str:
        """Get the current page HTML content."""
        if not self.page:
            raise RuntimeError("Browser not initialized")
        
        return await self.page.content()

    async def close(self):
        """Close the browser connection."""
        if self.browser:
            await self.browser.close()
            logger.info("[Agent] Browser closed")


async def main():
    """Main agent execution function."""
    task = os.getenv('AGENT_TASK', 'Visit https://google.com')
    
    logger.info(f"Task: {task}")
    
    # Initialize browser client
    client = ElectronBrowserClient()
    
    try:
        # Try to connect to Electron's embedded browser first
        connected = await client.connect()
        
        # If Electron mode fails, fall back to standalone Chrome
        if not connected:
            await client.fallback_to_standalone()
        
        # ============================================================================
        # Your automation code here
        # ============================================================================
        
        # Example 1: Simple navigation
        logger.info("[Agent] Starting task execution...")
        await client.navigate('https://news.ycombinator.com')
        await asyncio.sleep(2)
        
        # Example 2: Extract content
        logger.info("[Agent] Extracting page content...")
        title = await client.execute_script('document.title')
        logger.info(f"[Agent] Page title: {title}")
        
        # Example 3: Complex interaction
        logger.info("[Agent] Action: Scrolling down...")
        await client.execute_script('window.scrollBy(0, 500)')
        await asyncio.sleep(1)
        
        # Extract top stories
        stories = await client.execute_script("""
            Array.from(document.querySelectorAll('.athing')).slice(0, 5).map((el, i) => ({
                title: el.querySelector('.titleline > a')?.textContent || 'N/A',
                link: el.querySelector('.titleline > a')?.href || '#',
                rank: i + 1
            }))
        """)
        
        logger.info("[Agent] Extracted data:")
        for story in stories:
            logger.info(f"  {story['rank']}. {story['title']}")
        
        # ============================================================================
        # End of automation code
        # ============================================================================
        
        print("\n=== RESULT ===")
        print("Task completed successfully!")
        print(f"Extracted {len(stories)} articles from Hacker News")
        for i, story in enumerate(stories, 1):
            print(f"{i}. {story['title']}")
            print(f"   Link: {story['link']}")
        
        sys.exit(0)
        
    except Exception as e:
        logger.error(f"ERROR: {e}", exc_info=True)
        print(f"\n=== RESULT ===", file=sys.stderr)
        print(f"ERROR: Task failed", file=sys.stderr)
        sys.exit(1)
        
    finally:
        await client.close()


if __name__ == '__main__':
    asyncio.run(main())
