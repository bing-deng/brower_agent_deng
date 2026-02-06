#!/usr/bin/env bash
set -e

echo "==> Checking uv..."
if ! command -v uv &> /dev/null; then
    echo "uv not found. Install it first:"
    echo "  brew install uv          (macOS)"
    echo "  curl -LsSf https://astral.sh/uv/install.sh | sh  (Linux)"
    exit 1
fi

echo "==> Creating virtual environment & installing dependencies..."
uv sync

echo "==> Installing Playwright Chromium browser..."
uv run playwright install chromium

echo ""
echo "Done! To run the agent:"
echo "  1. Edit .env and add your API key"
echo "  2. uv run python main.py"
