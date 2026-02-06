# 统一窗口架构实现 - WebContentsView 集成方案

## 🎯 方案概述

采用 **Electron 30+ 的 WebContentsView** 方案，将控制面板和浏览器合并为一个统一的应用窗口。

### 架构对比

#### ❌ 原方案（双窗口）
```
Electron 窗口 (480x700)  |  外部 Chrome 窗口 (独立进程)
↓ IPC 通信
两个分离窗口，用户感知为两个软件
```

#### ✅ 新方案（单窗口统一）
```
主 Electron 窗口 (1400x800)
├─ 左侧 (480px)：控制面板 + 日志
└─ 右侧 (920px)：WebContentsView 嵌入浏览器
                ↓ 无需 IPC
                Python 直接通过 CDP 远程调试端口控制
```

---

## 核心技术栈

### 1. **Electron WebContentsView** (已实现)
- 在主窗口内嵌入一个 Chromium 实例（不是 iframe）
- 完整的浏览器功能：渲染、脚本执行、DOM 操作
- 独立的渲染进程，但视觉上统一

### 2. **Chrome DevTools Protocol (CDP)** (需实现)
- Python 通过端口 `9222` 连接到嵌入的 Chromium
- 无需启动外部 Chrome 进程
- 完整的浏览器自动化能力

### 3. **环境变量通信**
```bash
ELECTRON_DEBUG_PORT=9222           # CDP 端口
ELECTRON_WEB_CONTENTS_ID=<id>      # WebContents 唯一标识
```

---

## 实现细节

### 改动 1：main.js 窗口初始化

```javascript
// 创建统一窗口 (480 + 920 = 1400px)
mainWindow = new BrowserWindow({
  width: 1400,
  height: 800,
  title: 'AI Browser Agent',
  webPreferences: { /* ... */ },
});

// 创建内嵌浏览器视图
browserView = new WebContentsView({
  webPreferences: { nodeIntegration: false },
});

// 位置：右侧 (x: 480, y: 0, width: 920, height: 800)
mainWindow.contentView.addChildView(browserView);
browserView.setBounds({ x: 480, y: 0, width: 920, height: 800 });

// 初始化为空白页（Python 会通过 CDP 导航）
browserView.webContents.loadURL('about:blank');
```

### 改动 2：Python 环境变量

```javascript
const env = {
  ...process.env,
  AGENT_TASK: task,
  ELECTRON_DEBUG_PORT: 9222,
  ELECTRON_WEB_CONTENTS_ID: browserView.webContents.id,
};
```

### 改动 3：index.html 布局

```css
body {
  width: 480px;  /* 固定为左侧面板宽度 */
  height: 100vh;
  overflow: hidden;
}
```

---

## Python 后端改动（需完成）

### 步骤 1：安装 CDP 客户端

```bash
pip install pyppeteer  # 或 CDP 控制库
```

### 步骤 2：连接到 Electron 嵌入浏览器

```python
# agent_server.py
import os
from pyppeteer import connect

# 从环境变量读取
debug_port = os.getenv('ELECTRON_DEBUG_PORT', '9222')
web_contents_id = os.getenv('ELECTRON_WEB_CONTENTS_ID')

async def init_browser():
    # 连接到 Electron 的远程调试端口
    browser = await connect({
        'browserWSEndpoint': f'ws://localhost:{debug_port}/devtools/browser/{web_contents_id}'
    })
    
    page = (await browser.pages())[0]  # 获取第一个页面
    await page.goto('https://news.ycombinator.com')
    return page
```

### 步骤 3：停用外部 Chrome 启动

```python
# 注释掉以下代码
# async with await launch(headless=True):
#     browser = await connect(...)

# 改为连接到 Electron
page = await init_browser()
```

---

## 视觉合体的核心优势

✨ **一个应用，一个窗口**
- Alt+Tab 切换时，整体出现
- 窗口管理、最小化/最大化 统一控制
- 没有"浮窗"感觉

✨ **无缝交互**
- 控制面板（左）<-> 浏览器（右）直接共享上下文
- 点击日志链接可直接在右侧浏览器打开

✨ **性能优化**
- 无额外的进程启动开销
- 内存占用更低（共享 V8、Blink）
- 启动时间快

---

## 窗口大小配置

```
┌──────────────────────────────────────┐
│  控制面板     │      浏览器         │
│  (480px)      │     (920px)        │
│               │                    │
│  • 标题       │                    │
│  • 状态       │   ◀ 实时渲染       │
│  • 任务输入   │     网页内容        │
│  • 日志       │                    │
│               │                    │
└──────────────────────────────────────┘
   1400px 总宽度 × 800px 高度
```

### 响应式调整

如果窗口被用户拖拽改变大小，浏览器视图会自动调整：

```javascript
ipcMain.on('window-resized', () => {
  const { width, height } = mainWindow.getBounds();
  const browserWidth = width - 480;
  
  browserView.setBounds({
    x: 480,
    y: 0,
    width: browserWidth,
    height: height,
  });
});
```

---

## 完整实现检查清单

- ✅ **main.js 改动**
  - [x] 导入 WebContentsView
  - [x] 创建 1400x800 主窗口
  - [x] 初始化 WebContentsView 于右侧
  - [x] 传递环境变量到 Python
  - [x] 添加窗口大小变化处理

- ⏳ **Python 后端改动**（待完成）
  - [ ] 安装 CDP 客户端库（pyppeteer 或 cdp）
  - [ ] 从环境变量读取调试端口
  - [ ] 连接到 Electron 的 WebContents
  - [ ] 禁用外部 Chrome 启动
  - [ ] 测试导航和自动化功能

- ✅ **index.html 改动**
  - [x] 修改 body width 为 480px
  - [x] 保持所有功能（颜色、快捷键等）

---

## 测试步骤

### 1. 启动 Electron 应用

```bash
cd electron-app
npm start
```

你会看到一个 1400x800 的窗口，左侧是控制面板，右侧是空白页面。

### 2. 检查日志输出

```
[Electron] WebContents debugging ready on port 9222
[Electron] WebContents ID: 1
```

### 3. 更新 Python 后端

修改 `agent_server.py` 使用 CDP 连接。

### 4. 点击"Start Agent"

- 左侧：看到彩色日志
- 右侧：看到浏览器导航和页面加载

---

## 进阶优化（可选）

### 1. 添加分割线拖拽调整宽度

```javascript
// 在控制面板和浏览器之间添加可拖拽的分割线
const divider = document.createElement('div');
divider.className = 'panel-divider';
divider.addEventListener('mousedown', (e) => {
  // 允许用户拖拽改变左右面板宽度
});
```

### 2. 添加浏览器工具栏

```html
<!-- 在 WebContentsView 上层覆盖浏览器工具栏 -->
<div class="browser-toolbar">
  <input type="text" id="url-bar" placeholder="https://...">
  <button onclick="navigate()">Go</button>
</div>
```

### 3. 使用 Playwright 替代 pyppeteer

```python
from playwright.async_api import async_playwright

async def init_browser():
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp(
            f'ws://localhost:9222'
        )
        page = await browser.new_page()
        await page.goto('https://...')
```

---

## 常见问题排查

### Q: 右侧浏览器显示为空白？
**A:** 确认 Python 已启动并通过 CDP 成功连接。查看 main.js 控制台输出。

### Q: 环境变量没有被 Python 接收？
**A:** 检查 `spawn()` 的 env 配置，确保包含 `...process.env`。

### Q: 窗口拖拽时浏览器位置不对？
**A:** 添加 `on('move')` 事件处理器，实时调用 `resizeBrowserViewWithWindow()`。

---

## 下一步行动

1. **测试当前 Electron 应用**
   ```bash
   npm start
   ```

2. **安装 Python CDP 库**
   ```bash
   pip install pyppeteer
   # 或
   pip install playwright
   ```

3. **修改 agent_server.py**
   - 读取 `ELECTRON_DEBUG_PORT` 和 `ELECTRON_WEB_CONTENTS_ID`
   - 使用 CDP 连接到 Electron 的浏览器
   - 完整代码见下面的示例

4. **测试端到端流程**
   - 点击"Start Agent"
   - 观察左侧日志和右侧浏览器的协同工作

---

## Python 改动示例

### agent_server.py - CDP 集成模板

```python
import os
import sys
import asyncio
from pyppeteer import connect

async def main():
    task = os.getenv('AGENT_TASK', '')
    debug_port = os.getenv('ELECTRON_DEBUG_PORT', '9222')
    
    try:
        # 连接到 Electron 的嵌入浏览器
        browser = await connect({
            'browserWSEndpoint': f'ws://localhost:{debug_port}'
        })
        
        pages = await browser.pages()
        page = pages[0] if pages else await browser.newPage()
        
        print(f'[Agent] Connected to Electron browser')
        
        # 你的自动化代码
        await page.goto('https://news.ycombinator.com')
        print(f'[Agent] Navigated to Hacker News')
        
        # ... 执行任务 ...
        
        print('=== RESULT ===')
        print('Task completed successfully!')
        
    except Exception as e:
        print(f'ERROR: {e}', file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    asyncio.run(main())
```

---

这就是"合体"的终极方案！🚀 一个窗口，一个应用。
