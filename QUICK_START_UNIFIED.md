# 🚀 快速启动指南 - 统一窗口版本

## 一、前置要求

### 1. 系统依赖

- **Node.js** >= 18.x
- **Python** >= 3.10
- **uv** (Python 包管理器)

### 2. 安装 uv (如果还没有)

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

---

## 二、安装依赖

### 1. Python 依赖

```bash
# 在项目根目录
uv sync
```

这会安装:
- `browser_use` - AI Browser Agent 框架
- `playwright` - 浏览器自动化
- `openai` / `google-generativeai` - LLM SDK
- `python-dotenv` - 环境变量管理

### 2. Electron 依赖

```bash
cd electron-app
npm install
```

这会安装:
- `electron` ^35.0.0 - 桌面应用框架

---

## 三、配置 API Key

### 创建 `.env` 文件

在项目根目录创建 `.env` 文件:

```bash
# 使用 OpenAI (推荐)
OPENAI_API_KEY=sk-proj-...

# 或者使用 Google Gemini
GEMINI_API_KEY=...
```

**注意**: 只需要配置其中一个 API Key。

---

## 四、启动应用

### 方式 1: 直接启动

```bash
cd electron-app
npm start
```

### 方式 2: 开发模式(带详细日志)

```bash
cd electron-app
npm run dev
```

---

## 五、使用流程

### 1. 等待初始化 (首次启动约 3-5 秒)

启动后,你会看到:

```
┌─────────────────────────────────┐
│  AI Browser Agent               │
│  ────────────────────────────   │
│  🔵 Initializing...             │
│  ────────────────────────────   │
│  Task:                          │
│  ┌──────────────────────────┐  │
│  │ [Initializing...]        │◀── 按钮禁用
│  └──────────────────────────┘  │
│                                 │
│  Agent Log:                     │
│  [Electron] Starting backend... │
│  [AgentServer] Connecting...    │
│  [AgentServer] ✅ Connected!    │
│  [AgentServer] 🎯 Ready...      │◀── 看到这条消息
└─────────────────────────────────┘
```

### 2. 后端就绪

当看到 `Ready and waiting for tasks` 时:

- 状态变为: `🟢 Ready`
- "Start Agent" 按钮变为可用
- 右侧浏览器窗口已嵌入

### 3. 输入任务

在 Task 文本框中输入任务,例如:

```
Go to https://news.ycombinator.com and find the top 5 articles 
related to 'AI'. For each article, extract its title and link.
```

或者使用右上角的预设任务下拉菜单。

### 4. 执行任务

- **点击** "Start Agent" 按钮
- **或者** 按 `⌘↵` (Mac) / `Ctrl+Enter` (Windows)

你会看到:

- 状态变为: `🔵 Agent running...`
- 右侧浏览器开始自动操作
- 左侧日志实时显示 Agent 的思考过程

```
[AgentServer] 📋 New Task: Go to https://news.ycombinator.com...
[AgentServer] 🌐 Navigating to https://news.ycombinator.com
[AgentServer] 📄 Page loaded: Hacker News
[AgentServer] 📖 Analyzing page content...
[AgentServer] 🤖 Agent thinking...
[AgentServer] === RESULT ===
1. "GPT-5 is coming" - https://...
2. "Claude beats GPT-4" - https://...
...
[AgentServer] ✅ Task completed!
```

### 5. 查看结果

- 任务完成后,状态变为: `🟢 Done`
- 日志中会显示 `=== RESULT ===` 部分
- 可点击 "📋 Copy Result" 复制结果

### 6. 执行下一个任务

- **无需重启或关闭应用**
- 直接输入新任务
- 点击 "Start Agent"
- 后端已在待命状态,立即响应

---

## 六、故障排查

### 问题 1: 按钮一直显示 "Initializing..."

**可能原因**:
- Python 后端未启动
- CDP 连接失败
- 依赖缺失

**检查步骤**:

1. **查看日志** - 是否有错误信息?
   
2. **手动测试 CDP 连接**:
   ```bash
   # 1. 启动 Electron (在一个终端)
   cd electron-app && npm start
   
   # 2. 在浏览器中访问
   open http://localhost:9222
   ```
   应该看到可用的 targets 列表。

3. **手动测试 Python 后端**:
   ```bash
   # 在项目根目录
   export ELECTRON_CDP_URL=http://localhost:9222
   uv run python agent_server_unified.py
   ```
   应该看到:
   ```
   [AgentServer] 🚀 Initializing...
   [AgentServer] Connecting to Electron WebContentsView...
   [AgentServer] ✅ Connected! Browser contexts: 1
   [AgentServer] 🎯 Ready and waiting for tasks...
   ```

4. **检查依赖**:
   ```bash
   # 重新安装 Python 依赖
   uv sync --reinstall
   
   # 安装 Playwright 浏览器
   uv run playwright install chromium
   ```

### 问题 2: Python 后端报 "Connection refused"

**原因**: Electron 的 CDP 端口未开启

**解决**:

检查 `main.js` 是否包含:
```javascript
app.commandLine.appendSwitch('remote-debugging-port', '9222');
```

### 问题 3: 任务发送后无响应

**原因**: stdin 通信问题

**解决**:

1. 查看 Electron 控制台 (View → Toggle Developer Tools)
2. 检查是否有 "Task sent to Python" 日志
3. 重启应用

### 问题 4: LLM API 调用失败

**症状**: 日志显示 "No API key found" 或 "401 Unauthorized"

**解决**:

1. **检查 .env 文件**:
   ```bash
   cat .env
   ```
   确保包含有效的 API Key。

2. **测试 API Key**:
   ```bash
   # OpenAI
   curl https://api.openai.com/v1/models \
     -H "Authorization: Bearer $OPENAI_API_KEY"
   
   # Gemini
   curl "https://generativelanguage.googleapis.com/v1/models?key=$GEMINI_API_KEY"
   ```

3. **确保 .env 被加载**:
   在 `agent_server_unified.py` 开头应该有:
   ```python
   from dotenv import load_dotenv
   load_dotenv()
   ```

### 问题 5: 右侧浏览器窗口是空白的

**原因**: WebContentsView 未正确创建或定位

**解决**:

1. 调整窗口大小触发重绘
2. 检查 Electron 版本: `npm list electron`
   - 应该 >= 30.0.0
3. 查看 `main.js` 中的 `createBrowserView()` 函数

---

## 七、开发技巧

### 1. 查看 Electron 开发者工具

在应用中按 `⌘⌥I` (Mac) 或 `Ctrl+Shift+I` (Windows)

### 2. 查看浏览器开发者工具

右键点击右侧浏览器区域 → "Inspect Element"

### 3. 实时调试 Python 代码

在 `agent_server_unified.py` 中添加:
```python
import pdb; pdb.set_trace()  # 断点
```

### 4. 查看 CDP 协议消息

在 Playwright 中启用调试:
```bash
DEBUG=pw:protocol uv run python agent_server_unified.py
```

### 5. 修改窗口布局

编辑 `main.js`:
```javascript
const panelWidth = 480;  // 改为 400 或 600
```

---

## 八、性能优化

### 1. 加快启动速度

**缓存 Playwright 浏览器**:
```bash
# 预下载浏览器
uv run playwright install chromium
```

**使用更快的 LLM**:
```python
# 在 agent_server_unified.py 中
ChatOpenAI(model="gpt-4o-mini")  # 更快更便宜
ChatGoogle(model="gemini-2.0-flash")  # 极快
```

### 2. 减少内存占用

**限制浏览器上下文**:
```python
# 在 execute_task 中,每次关闭页面
await page.close()
```

**定期清理**:
```python
# 每 N 个任务后重连
if task_count % 10 == 0:
    await self.cleanup()
    await self.initialize()
```

---

## 九、下一步

- 📖 阅读完整架构文档: [`STARTUP_TOGETHER_GUIDE.md`](./STARTUP_TOGETHER_GUIDE.md)
- 🔧 自定义 Agent 行为: 编辑 `agent_server_unified.py`
- 🎨 自定义 UI: 编辑 `electron-app/index.html`
- 🚀 打包应用: 使用 `electron-builder`

---

## 十、获取帮助

### 报告问题

请提供:
1. 错误日志(包括 Electron 和 Python 日志)
2. 系统信息: `uname -a` (macOS/Linux) 或 `systeminfo` (Windows)
3. 依赖版本: `uv pip list` 和 `npm list`

### 常用命令速查

```bash
# 启动应用
cd electron-app && npm start

# 查看 Python 依赖
uv pip list

# 更新 Electron
cd electron-app && npm install electron@latest

# 重新安装所有依赖
uv sync --reinstall && cd electron-app && npm install

# 查看 CDP 端口
lsof -i :9222

# 手动测试 Python 后端
ELECTRON_CDP_URL=http://localhost:9222 uv run python agent_server_unified.py
```

---

**祝你使用愉快!** 🎉

如果有任何问题,请参考 [`STARTUP_TOGETHER_GUIDE.md`](./STARTUP_TOGETHER_GUIDE.md) 获取更详细的文档。
