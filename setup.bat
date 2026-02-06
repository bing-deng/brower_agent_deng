@echo off

echo ==> Checking uv...
where uv >nul 2>nul
if %errorlevel% neq 0 (
    echo uv not found. Install it first:
    echo   powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
    exit /b 1
)

echo ==> Creating virtual environment ^& installing dependencies...
uv sync

echo ==> Installing Playwright Chromium browser...
uv run playwright install chromium

echo.
echo Done! To run the agent:
echo   1. Edit .env and add your API key
echo   2. uv run python main.py
