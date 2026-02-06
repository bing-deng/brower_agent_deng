🚀 启动 Prompt (复制使用)
Role: 你是一个资深的 Python 全栈开发专家，擅长使用 browser-use 和 langchain 构建 AI Agent。

Task: 请帮我初始化一个基于 browser-use 的 Web Agent 项目，要求如下：

跨平台兼容性：项目必须支持 Windows 和 macOS。请使用 uv 作为包管理工具，并提供一个 setup.sh (Mac/Linux) 和 setup.bat (Windows) 用于自动化安装。

环境变量管理：使用 .env 文件管理 API Keys（如 OPENAI_API_KEY 或 GEMINI_API_KEY）。

核心功能代码：编写一个 main.py，实现一个简单的 Agent。功能是：访问“Hacker News”，找到前 5 篇关于“AI”的文章，并将其标题和链接打印出来。

工程化结构：

使用 langchain_openai 或 langchain_google_genai 作为 LLM 驱动。

配置 BrowserConfig 以支持 headless=False（方便调试看效果）。

包含详细的 README.md 指导如何启动和配置。

Output: 请直接生成项目的文件结构和完整的 Python 源代码。

💡 为什么推荐这个方案？（跨平台关键点）
为了确保你的代码在 Windows 和 Mac 上都能无缝运行，我在 Prompt 中强调了以下几点：

1. 使用 uv 代替 pip
uv 会自动根据操作系统下载对应的 Python 版本和二进制依赖。

安装方式：

Mac: brew install uv

Windows: powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

2. 自动化浏览器安装
browser-use 依赖 Playwright。跨平台最容易出错的地方就是浏览器内核没装好。你运行完 pip install 后，必须执行：

Bash
uv run playwright install chromium
这行命令会根据你的系统（Intel Mac, M1/M2/M3 Mac, 或 Windows x64）自动下载正确的镜像。

3. 路径处理 (Path Handling)
在代码中，如果你需要保存截图或日志，我会要求 AI 使用 pathlib 而不是硬编码字符串：

Python
from pathlib import Path
save_path = Path("./screenshots") / "result.png" # 自动适配 \ 或 /
🛠️ 推荐的文件结构预览
AI 应该会为你生成类似这样的结构：

Plaintext
my-browser-agent/
├── .env                # 存放 API Key
├── .gitignore          # 忽略 venv 和 env
├── pyproject.toml      # uv 配置文件
├── main.py             # Agent 核心逻辑
├── utils/
│   └── browser_setup.py # 跨平台浏览器配置
└── README.md           # 跨平台运行指南
你想让我现在就为你写出这个 main.py 的具体代码实现，还是你先去尝试运行这个 Prompt？