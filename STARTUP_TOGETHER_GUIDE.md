# 🚀 启动即合体 - 统一窗口架构指南

## 概述

这是一个"启动即合体"的 AI Browser Agent 应用,实现了 Electron 和浏览器的完美融合体验。

**核心理念**: 应用启动时,后端 AI Agent 就已经准备就绪,用户无需等待"开机",随时可以下达任务。

---

## 🏗️ 架构设计

### 组件关系

```
┌─────────────────────────────────────────────────────────┐
│                    Electron 主窗口                       │
│  ┌──────────────────┐  ┌───────────────────────────┐   │
│  │   控制面板 (UI)   │  │  WebContentsView (浏览器) │   │
│  │  - 任务输入框     │  │                           │   │
│  │  - 状态显示       │  │  [Chromium 嵌入式浏览器]   │   │
│  │  - 日志输出       │  │                           │   │
│  └──────────────────┘  └───────────────────────────┘   │
│         ↕ IPC                    ↕ CDP (9222 端口)      │
└─────────────────────────────────────────────────────────┘
                           ↕ stdin/stdout
         ┌─────────────────────────────────────┐
         │   Python Backend (Unified Server)   │
         │  - 启动时立即初始化并连接 CDP       │
         │  - 保持待命,监听 stdin 任务指令     │
         │  - 使用 Playwright + LLM 执行任务   │
         └─────────────────────────────────────┘
```

### 关键特性

1. **零等待启动**: Electron 启动时同步启动 Python 后端
2. **统一窗口**: WebContentsView 嵌入式浏览器,视觉上是一个完整的应用
3. **持久连接**: Python 通过 CDP (Chrome DevTools Protocol) 连接到 Electron 的浏览器
4. **任务队列**: 通过 stdin/stdout 通信,可以连续执行多个任务而无需重启

---

## 🔧 实现细节

### 1. Electron 主进程 (`main.js`)

#### 关键修改点:

**a) 启动时开启 Remote Debugging 端口**
```javascript
// 在 app 启动前就开启 CDP 端口
app.commandLine.appendSwitch('remote-debugging-port', '9222');
```

**b) 窗口创建后立即启动 Python 后端**
```javascript
function createWindow() {
  // ... 创建窗口和 WebContentsView ...
  
  // 延迟 1 秒,确保 CDP 端口已就绪
  setTimeout(() => {
    startPythonInStandbyMode();
  }, 1000);
}
```

**c) 通过 stdin 发送任务(而非重启进程)**
```javascript
function sendTaskToPython(task) {
  const taskJson = JSON.stringify({ task }) + '\n';
  pythonProcess.stdin.write(taskJson);
}
```

### 2. Python 统一后端 (`agent_server_unified.py`)

#### 核心类: `UnifiedAgentServer`

**a) 初始化阶段**
```python
async def initialize(self):
    # 1. 连接到 Electron 的 CDP 端口
    self.playwright = await async_playwright().start()
    self.browser = await self.playwright.chromium.connect_over_cdp(
        "http://localhost:9222"
    )
    
    # 2. 获取或创建 BrowserContext
    self.context = self.browser.contexts[0]
    
    # 3. 进入待命状态
    print("Ready and waiting for tasks...")
```

**b) 持续监听任务**
```python
async def run_forever(self):
    while True:
        line = await loop.run_in_executor(None, sys.stdin.readline)
        data = json.loads(line)
        task = data.get("task", "")
        await self.execute_task(task)
```

**c) 执行任务**
- 在已连接的 BrowserContext 中创建新页面
- 导航到目标 URL
- 使用 LLM 分析页面内容
- 执行任务并输出结果
- 关闭页面但保持连接

### 3. UI 前端 (`index.html`)

#### 状态感知

**a) 启动时状态**
```javascript
// 初始状态:后端未就绪
let isBackendReady = false;
startBtn.disabled = true;
startBtn.innerHTML = '<div>Initializing...</div>';
```

**b) 检测后端就绪**
```javascript
// 监听日志中的关键消息
if (text.includes('Ready and waiting')) {
  isBackendReady = true;
  startBtn.disabled = false;
  setStatus('Ready', 'done');
}
```

**c) 任务执行时检查**
```javascript
function handleStart() {
  if (!isBackendReady) {
    appendLog('[UI] ⚠️ Backend is still initializing. Please wait a moment.\n');
    return;
  }
  // ... 发送任务 ...
}
```

---

## 🚦 启动流程

1. **用户启动 Electron 应用** (`npm start` 或双击 app)
   
2. **Electron 主进程启动**
   - 开启 CDP 端口 9222
   - 创建主窗口 (1400x800)
   - 创建 WebContentsView (嵌入式浏览器)
   - 加载控制面板 UI (`index.html`)

3. **UI 初始化**
   - 显示状态: "Initializing..."
   - 禁用 "Start Agent" 按钮

4. **Electron 启动 Python 后端** (延迟 1 秒)
   ```bash
   uv run python agent_server_unified.py
   ```
   - 环境变量: `ELECTRON_CDP_URL=http://localhost:9222`

5. **Python 后端初始化**
   - 连接到 CDP 端口
   - 获取 BrowserContext
   - 输出: "Ready and waiting for tasks..."

6. **UI 检测到后端就绪**
   - 启用 "Start Agent" 按钮
   - 显示状态: "Ready"
   - 用户可以开始输入任务

7. **用户点击 "Start Agent"**
   - Electron 发送 JSON 任务到 Python 的 stdin
   - Python 在已连接的浏览器中执行任务
   - 实时输出日志到 UI

8. **任务完成**
   - Python 保持运行,继续待命
   - 用户可以立即执行下一个任务

---

## 📋 使用指南

### 基本使用

1. **启动应用**
   ```bash
   cd electron-app
   npm start
   ```

2. **等待初始化** (约 2-3 秒)
   - 观察左侧控制面板的状态
   - 当看到 "Ready" 时,后端已就绪

3. **输入任务**
   - 在文本框中输入任务描述
   - 例如: "Go to https://news.ycombinator.com and find the top 5 AI articles"

4. **执行任务**
   - 点击 "Start Agent" 或按 `⌘↵`
   - 观察右侧浏览器自动执行操作
   - 左侧日志实时显示 Agent 的思考和行动

5. **查看结果**
   - 任务完成后,日志中会显示 `=== RESULT ===`
   - 可以点击 "Copy Result" 复制结果

6. **继续下一个任务**
   - 无需关闭或重启,直接输入新任务
   - 后端已经在待命状态,可立即执行

### 快捷键

- `⌘↵` (Cmd+Enter): 启动任务
- `Esc`: 停止任务 (发送中断信号)
- `📌` 按钮: 窗口置顶

### 预设任务

使用右上角的下拉菜单快速选择预设任务:
- **Hacker News Top 5**: 抓取 HN 热门 AI 文章
- **Google Search**: 搜索最新 AI 新闻
- **Wikipedia Search**: 查询维基百科条目
- **Weather Forecast**: 获取天气预报

---

## 🔍 调试与排错

### 查看 CDP 连接状态

1. **检查 Electron 是否开启 CDP**
   - 在浏览器中访问: `http://localhost:9222`
   - 应该看到可用的 targets 列表

2. **检查 Python 是否成功连接**
   - 查看控制面板的日志
   - 应该看到: `[AgentServer] ✅ Connected! Browser contexts: 1`

### 常见问题

#### Q1: 按钮一直显示 "Initializing..."

**原因**: Python 后端未成功启动或未连接到 CDP

**解决方法**:
1. 检查 Python 依赖是否安装: `uv sync`
2. 检查 9222 端口是否被占用: `lsof -i :9222`
3. 查看 Electron 控制台的错误信息

#### Q2: 任务发送后没有反应

**原因**: stdin 通信问题或 Python 进程崩溃

**解决方法**:
1. 查看控制面板日志,是否有错误信息
2. 检查 Python 进程是否仍在运行
3. 重启应用

#### Q3: 浏览器窗口没有显示在右侧

**原因**: WebContentsView 未正确创建

**解决方法**:
1. 检查 Electron 版本 >= 30
2. 查看 `main.js` 中的 `createBrowserView()` 函数
3. 调整窗口大小触发重绘

#### Q4: LLM API 调用失败

**原因**: 缺少 API Key 或配置错误

**解决方法**:
1. 创建 `.env` 文件,添加:
   ```
   OPENAI_API_KEY=sk-...
   # 或
   GEMINI_API_KEY=...
   ```
2. 重启应用

---

## 🎨 自定义与扩展

### 修改窗口布局

**调整控制面板宽度** (`main.js`):
```javascript
const panelWidth = 480; // 改为你想要的宽度(如 400 或 600)
```

**全屏模式**:
```javascript
mainWindow = new BrowserWindow({
  width: screen.getPrimaryDisplay().workAreaSize.width,
  height: screen.getPrimaryDisplay().workAreaSize.height,
  // ...
});
```

### 集成更强大的 Agent

目前 `agent_server_unified.py` 使用的是简化版的任务执行逻辑。

要集成完整的 `browser_use` Agent:

```python
# 方案 1: 使用 browser_use 的 Browser(但需要它支持外部 CDP)
from browser_use import Browser, Agent

# 在 execute_task 中:
browser_use_instance = Browser(
    config=BrowserConfig(headless=False),
    # 尝试传入已连接的 playwright browser
)

agent = Agent(
    task=task,
    llm=self.llm,
    browser=browser_use_instance,
)

result = await agent.run()
```

**注意**: `browser_use` 可能不直接支持连接到已有的 CDP 端口。你可能需要:
- 修改 `browser_use` 源码
- 或者使用方案 2:让 Python 启动自己的浏览器,但通过 window positioning 让它和 Electron 窗口对齐

### 添加任务历史记录

**在 `index.html` 中添加**:
```javascript
let taskHistory = [];

function handleStart() {
  // ... existing code ...
  taskHistory.push({ task, timestamp: Date.now() });
  localStorage.setItem('taskHistory', JSON.stringify(taskHistory));
}

// 加载历史记录
function loadHistory() {
  const saved = localStorage.getItem('taskHistory');
  if (saved) {
    taskHistory = JSON.parse(saved);
    // 显示在 UI 中
  }
}
```

---

## 🔄 与传统方案对比

### 传统方案 (agent_server.py)

```
用户点击"开始" 
  ↓
Electron 启动新的 Python 进程
  ↓
Python 启动新的浏览器窗口
  ↓
执行任务
  ↓
Python 进程退出,浏览器关闭
  ↓
下一个任务需要重复上述流程 (10-20 秒启动时间)
```

**缺点**:
- 每次任务都要等待浏览器启动
- 浏览器窗口独立,不是统一体验
- 资源消耗大(频繁启停)

### 启动即合体方案 (agent_server_unified.py)

```
应用启动时
  ↓
Electron + Python + 浏览器 同时初始化 (一次性,3 秒)
  ↓
保持待命状态
  ↓
用户点击"开始"
  ↓
立即在已连接的浏览器中执行 (<1 秒)
  ↓
执行完成,回到待命状态
  ↓
可立即执行下一个任务
```

**优点**:
- ✅ 零等待:任务执行即刻响应
- ✅ 统一窗口:Electron + 浏览器融为一体
- ✅ 资源高效:浏览器保持连接,无需重启
- ✅ 用户体验:感觉像一个本地应用

---

## 🚀 部署建议

### 开发环境

```bash
# 启动开发模式
cd electron-app
npm start
```

### 生产打包

```bash
# 1. 安装打包工具
npm install --save-dev electron-builder

# 2. 在 package.json 中添加
{
  "build": {
    "appId": "com.yourcompany.browseragent",
    "productName": "AI Browser Agent",
    "files": [
      "**/*",
      "../agent_server_unified.py",
      "../utils/**/*",
      "!node_modules/**/*"
    ],
    "extraResources": [
      {
        "from": "../",
        "to": "python",
        "filter": ["*.py", "utils/**", ".env"]
      }
    ]
  }
}

# 3. 打包
npm run build
```

### Docker 部署 (高级)

如果需要在服务器上运行(带 X11 forwarding):

```dockerfile
FROM python:3.11

# 安装 Electron 依赖
RUN apt-get update && apt-get install -y \
    libgtk-3-0 libnotify4 libnss3 libxss1 \
    libxtst6 xdg-utils libatspi2.0-0 \
    libdrm2 libgbm1 libxcb-dri3-0

# 安装 Node.js
RUN curl -fsSL https://deb.nodesource.com/setup_18.x | bash -
RUN apt-get install -y nodejs

# 复制项目
COPY . /app
WORKDIR /app

# 安装依赖
RUN npm install
RUN pip install -r requirements.txt

# 启动
CMD ["npm", "start"]
```

---

## 📚 相关文档

- [Electron WebContentsView API](https://www.electronjs.org/docs/latest/api/web-contents-view)
- [Chrome DevTools Protocol](https://chromerdevtools.github.io/devtools-protocol/)
- [Playwright CDP](https://playwright.dev/python/docs/api/class-browsertype#browser-type-connect-over-cdp)
- [browser_use Documentation](https://github.com/browser-use/browser-use)

---

## 🎯 下一步优化

1. **任务队列管理**: 支持同时排队多个任务
2. **会话持久化**: 保存浏览器的 cookies 和状态
3. **多窗口支持**: 同时控制多个浏览器标签页
4. **实时截图**: 在控制面板中显示浏览器截图
5. **语音控制**: 通过语音下达任务指令
6. **插件系统**: 支持自定义 Agent 行为和工具

---

## 💡 最后的话

这个"启动即合体"的架构实现了真正的"它就在那儿等着我"的体验。用户不再需要等待"开机",AI Agent 随时待命,随时响应。

这种设计不仅提升了用户体验,也为未来的扩展打下了坚实的基础。无论是多任务并行、会话管理,还是更复杂的 Agent 编排,都可以在这个架构上轻松实现。

**欢迎贡献和反馈!** 🚀
