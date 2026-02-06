# 🚀 快速启动指南 - 统一窗口模式

## 现状

Electron 已升级为统一窗口架构：
- **左侧**：控制面板 (480px)
- **右侧**：WebContentsView 嵌入浏览器 (920px)
- **总尺寸**：1400x800

## 3 步启动

### 1️⃣ 安装 Python CDP 库

```bash
pip install pyppeteer
```

或者使用 Playwright（更现代）：

```bash
pip install playwright
```

### 2️⃣ 更新 agent_server.py

**选项 A：使用提供的模板**

复制 `agent_server_cdp_template.py` 的核心逻辑到你的 `agent_server.py`：

```python
import os
from pyppeteer import connect

async def init_browser():
    debug_port = os.getenv('ELECTRON_DEBUG_PORT', '9222')
    browser = await connect({
        'browserWSEndpoint': f'ws://localhost:{debug_port}'
    })
    page = (await browser.pages())[0]
    return page

# 在主函数中
page = await init_browser()
await page.goto('https://news.ycombinator.com')
```

**选项 B：最小化改动**

如果已有 pyppeteer 代码，只需改一处：

```python
# ❌ 旧：
browser = await launch()

# ✅ 新：
browser = await connect({
    'browserWSEndpoint': f'ws://localhost:{os.getenv("ELECTRON_DEBUG_PORT", "9222")}'
})
```

### 3️⃣ 启动应用

```bash
cd electron-app
npm start
```

你会看到：
- 左侧：控制面板
- 右侧：空白页面（等待 Python 导航）
- 控制台：`[Electron] WebContents debugging ready on port 9222`

## 测试

1. 在控制面板填入任务
2. 点击 "Start Agent"
3. 观察：
   - **左侧日志**：彩色输出 (cyan, orange, green)
   - **右侧浏览器**：实时渲染页面

## 环境变量（自动设置）

| 变量 | 值 | 用途 |
|------|-----|------|
| `ELECTRON_DEBUG_PORT` | `9222` | CDP 远程调试端口 |
| `ELECTRON_WEB_CONTENTS_ID` | `1` | WebContents 唯一标识 |
| `AGENT_TASK` | 用户输入 | 任务描述 |

## 常见问题

### 右侧浏览器显示为空白？

**原因**：Python 没有连接或没有导航

**解决**：
1. 检查 `agent_server.py` 是否调用了 `connect()`
2. 查看控制台是否有 `Connected to Electron` 日志
3. 确保 `ELECTRON_DEBUG_PORT` 被正确读取

### pyppeteer 连接超时？

**原因**：Electron 还没启动或 WebContentsView 还没初始化

**解决**：
1. 确保先运行 `npm start`
2. 等待 2-3 秒再点击 "Start Agent"
3. 检查防火墙是否阻止 localhost:9222

### 如何调试 CDP 连接？

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# 这样会看到详细的连接日志
browser = await connect({
    'browserWSEndpoint': f'ws://localhost:9222'
})
```

## 下一步优化

### 可选：添加浏览器工具栏

在右侧浏览器上方添加地址栏：

```html
<!-- electron-app/index.html -->
<div id="browser-toolbar">
  <input id="url-input" type="text" placeholder="https://...">
  <button onclick="navigateTo()">Go</button>
</div>
```

```javascript
async function navigateTo() {
  const url = document.getElementById('url-input').value;
  await window.agent.navigate(url);  // 新增 IPC 方法
}
```

### 可选：使用 Playwright 替代 pyppeteer

```python
from playwright.async_api import async_playwright

async with async_playwright() as p:
    browser = await p.chromium.connect_over_cdp(
        f'ws://localhost:9222'
    )
    page = await browser.new_page()
    await page.goto('https://...')
```

## 完整生命周期流程

```
┌─ npm start ─────────────────────────┐
│                                      │
│ 1. Electron 启动                     │
│    ├─ 创建 1400x800 窗口            │
│    ├─ 加载 index.html (左侧)        │
│    └─ 创建 WebContentsView (右侧)   │
│       └─ 监听 9222 端口             │
│                                      │
│ 2. 等待用户输入                      │
│    └─ 在控制面板填任务、点击开始    │
│                                      │
│ 3. Electron 启动 Python              │
│    ├─ 设置环境变量                   │
│    │  ├─ ELECTRON_DEBUG_PORT=9222   │
│    │  ├─ ELECTRON_WEB_CONTENTS_ID=1 │
│    │  └─ AGENT_TASK=...             │
│    └─ spawn('uv', ['run', ...])    │
│                                      │
│ 4. Python 连接 CDP                   │
│    ├─ connect(ws://localhost:9222)  │
│    └─ 获取 page 对象                │
│                                      │
│ 5. Python 自动化执行                 │
│    ├─ page.goto('...')              │
│    ├─ page.evaluate(...)            │
│    └─ 打印日志到 stdout/stderr      │
│                                      │
│ 6. Electron 接收日志                 │
│    ├─ pythonProcess.stdout.on()     │
│    └─ webContents.send('agent-log') │
│                                      │
│ 7. 渲染进程更新 UI                   │
│    ├─ 左侧：彩色日志                │
│    └─ 右侧：实时浏览器渲染          │
│                                      │
│ 8. Python 完成，打印 RESULT         │
│    └─ process.exit(0)               │
│                                      │
│ 9. Electron 收到 exit               │
│    └─ 显示 "Copy Result" 按钮       │
│                                      │
└─────────────────────────────────────┘
```

## 文件清单

| 文件 | 改动 | 说明 |
|------|------|------|
| `electron-app/main.js` | ✅ | WebContentsView 集成 |
| `electron-app/index.html` | ✅ | UI 优化 + 480px 宽度 |
| `electron-app/preload.js` | ✓ | 无需改动 |
| `agent_server.py` | ⏳ | **需要更新为 CDP 模式** |
| `agent_server_cdp_template.py` | ✨ | 参考模板 |

## 验证清单

- [ ] `npm start` 能启动窗口 (1400x800)
- [ ] 左侧显示控制面板，右侧显示空白页
- [ ] 控制台输出 `WebContents debugging ready on port 9222`
- [ ] 安装了 `pyppeteer` 或 `playwright`
- [ ] `agent_server.py` 已改为 CDP 连接模式
- [ ] 点击 "Start Agent" 后，右侧浏览器能显示网页
- [ ] 左侧日志显示彩色输出

完成以上步骤后，你就有了一个真正"合体"的 AI 浏览器控制面板！🎉

---

## 需要帮助？

如果卡在某个步骤，检查：

1. **Electron 启动失败？**
   ```bash
   cd electron-app && npm install
   npm start
   ```

2. **Python 连接失败？**
   ```bash
   pip install pyppeteer
   python agent_server.py  # 直接测试
   ```

3. **WebContentsView 显示空白？**
   - 检查浏览器进程是否正在运行 (活动监视器)
   - 查看主进程日志 (main.js console)

祝你好运！🚀
