import os
from pathlib import Path

from browser_use import BrowserProfile


def get_browser_config(headless: bool = False) -> BrowserProfile:
    """Create a cross-platform BrowserProfile."""
    return BrowserProfile(
        headless=headless,
        disable_security=False,
    )


def ensure_screenshots_dir() -> Path:
    """Ensure screenshots directory exists and return its path."""
    screenshots_dir = Path("./screenshots")
    screenshots_dir.mkdir(exist_ok=True)
    return screenshots_dir
