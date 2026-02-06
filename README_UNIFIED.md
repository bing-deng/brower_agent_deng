# 🤖 AI Browser Agent - 启动即合体版

> **"它就在那儿等着我"** - 一个真正即时响应的 AI 浏览器自动化助手

[![Electron](https://img.shields.io/badge/Electron-35.0-blue)](https://www.electronjs.org/)
[![Python](https://img.shields.io/badge/Python-3.10+-green)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/Playwright-Latest-red)](https://playwright.dev/)

---

## 📖 简介

这是一个创新的 AI Browser Agent 应用,实现了 **Electron 和浏览器的完美融合**。

不同于传统方案(每次任务都要启动浏览器,等待 10-20 秒),这个应用采用**"启动即合体"**架构:

- ✨ **应用启动时,AI Agent 就已就绪**
- ⚡ **任务执行<1 秒响应,无需等待**
- 🎯 **统一窗口体验,Electron + 浏览器合二为一**
- 🔄 **连续任务无缝切换,保持状态**

---

## 🎥 效果演示

```
┌────────────────────────────────────────────────────────┐
│  🤖 AI Browser Agent                            📌     │
├──────────────────────────┬─────────────────────────────┤
│  🟢 Ready                │                             │
│  ─────────────────────   │                             │
│  📋 Task:                │    🌐 嵌入式浏览器            │
│  ┌────────────────────┐  │                             │
│  │ Go to HN and find  │  │    [Chrome 运行中...]       │
│  │ top 5 AI articles  │  │                             │
│  └────────────────────┘  │    ↑ 实时显示页面           │
│                          │    ↑ Agent 自动操作         │
│  [Start Agent] [Stop]    │                             │
│                          │                             │
│  Agent Log:              │                             │
│  ┌────────────────────┐  │                             │
│  │ [Agent] Ready...   │  │                             │
│  │ [Agent] Task: ...  │  │                             │
│  │ [Agent] 🌐 Nav...  │  │                             │
│  │ [Agent] ✅ Done!   │  │                             │
│  └────────────────────┘  │                             │
└──────────────────────────┴─────────────────────────────┘

点击 "Start Agent" → ⚡ 立即执行 (无需等待浏览器启动)
```

---

## 🚀 快速开始

### 1. 安装依赖

```bash
# 1.1 安装 Python 依赖
uv sync

# 1.2 安装 Electron 依赖
cd electron-app
npm install
cd ..
```

### 2. 配置 API Key

创建 `.env` 文件:

```bash
# 选择其一
OPENAI_API_KEY=sk-proj-...
# 或
GEMINI_API_KEY=...
```

### 3. 启动应用

```bash
cd electron-app
npm start
```

### 4. 等待初始化 (3-5 秒)

看到 **"Ready and waiting for tasks"** 时,即可使用!

### 5. 输入任务并执行

- 输入任务描述
- 点击 "Start Agent" 或按 `⌘↵`
- 观察 AI 自动操作浏览器

**就是这么简单!** 🎉

---

## 💡 核心特性

### 🚀 即时响应

- **传统方案**: 点击按钮 → 等待 10-20 秒 → 任务开始
- **启动即合体**: 点击按钮 → **<1 秒** → 任务开始 ⚡

### 🎨 统一窗口

- 左侧: 控制面板 (任务输入、日志、状态)
- 右侧: 嵌入式浏览器 (实时显示 Agent 操作)
- 一个窗口搞定一切,无需手动排列窗口

### 🔄 连续任务

- 执行完一个任务后,**立即可以执行下一个**
- 保持浏览器状态 (cookies, localStorage)
- 无需重启或等待

### 🧠 智能 Agent

- 基于 `browser_use` 框架
- 支持 GPT-4, Gemini 等 LLM
- 自动理解任务并执行

### 🎯 易于使用

- 预设任务一键选择
- 实时彩色日志
- 任务结果一键复制
- 快捷键支持

---

## 📋 使用示例

### 示例 1: 抓取新闻

**任务**:
```
Go to https://news.ycombinator.com and find the top 5 articles 
related to 'AI'. For each article, extract its title and link.
```

**结果**:
```
=== RESULT ===
1. "GPT-5 Training Complete" - https://...
2. "Claude 3.5 Beats GPT-4" - https://...
3. "Local LLMs Getting Smarter" - https://...
4. "AI Regulation Update" - https://...
5. "OpenAI Announces Sora" - https://...
```

### 示例 2: 搜索信息

**任务**:
```
Search Google for "best AI coding tools 2026" and summarize 
the top 3 results.
```

### 示例 3: 表单填写

**任务**:
```
Go to https://example.com/contact and fill out the form with:
Name: John Doe
Email: john@example.com
Message: Interested in your AI services
Then submit the form.
```

---

## 🏗️ 技术架构

### 核心组件

1. **Electron** (主窗口)
   - 控制面板 UI
   - WebContentsView (嵌入式浏览器)
   - IPC 通信管理

2. **Python Backend** (AI Agent)
   - Playwright CDP 连接
   - LLM 推理 (OpenAI / Gemini)
   - 任务执行引擎

3. **通信层**
   - CDP (Chrome DevTools Protocol): Electron ↔ Browser
   - stdin/stdout: Electron ↔ Python
   - IPC: UI ↔ Electron Main

### 数据流

```
用户输入任务
    ↓
UI (HTML/JS)
    ↓ IPC
Electron Main
    ↓ stdin (JSON)
Python Backend
    ↓ CDP
嵌入式浏览器
    ↓ 执行任务
返回结果
    ↓ stdout
Electron Main
    ↓ IPC
UI 显示结果
```

---

## 📚 文档

- 📖 **[完整架构指南](./STARTUP_TOGETHER_GUIDE.md)** - 深入了解设计和实现
- 🚀 **[快速启动指南](./QUICK_START_UNIFIED.md)** - 详细的安装和使用说明
- 📊 **[架构对比](./ARCHITECTURE_COMPARISON.md)** - 与传统方案的对比
- 🧪 **[测试 CDP 连接](./test_cdp_connection.py)** - 测试脚本

---

## 🔧 开发

### 项目结构

```
.
├── agent_server_unified.py     # 🚀 统一后端 (启动即合体)
├── agent_server.py             # 传统后端 (每次重启)
├── electron-app/
│   ├── main.js                 # Electron 主进程
│   ├── preload.js              # IPC 桥接
│   ├── index.html              # 控制面板 UI
│   └── package.json
├── utils/
│   └── browser_setup.py
├── .env                        # API Keys
├── pyproject.toml              # Python 依赖
└── README_UNIFIED.md           # 本文档
```

### 运行测试

```bash
# 1. 先启动 Electron
cd electron-app && npm start

# 2. 在另一个终端,测试 CDP 连接
python test_cdp_connection.py
```

### 调试模式

```bash
# Electron 开发者工具
cd electron-app
npm run dev

# Python 调试日志
DEBUG=pw:protocol uv run python agent_server_unified.py
```

---

## 🎨 自定义

### 修改窗口布局

编辑 `electron-app/main.js`:

```javascript
// 调整控制面板宽度
const panelWidth = 480;  // 改为 400 或 600

// 调整窗口大小
mainWindow = new BrowserWindow({
  width: 1400,   // 改为你想要的宽度
  height: 800,   // 改为你想要的高度
});
```

### 添加自定义任务

编辑 `electron-app/index.html`:

```javascript
const PRESETS = {
  hn: '...',
  myTask: 'Go to my website and do something',  // 新增
};
```

### 集成自己的 LLM

编辑 `agent_server_unified.py`:

```python
def get_llm():
    return YourCustomLLM(
        model="your-model",
        api_key="...",
    )
```

---

## 🐛 故障排查

### 问题: 按钮一直显示 "Initializing..."

**解决**:
1. 检查 Python 后端是否启动成功
2. 运行测试脚本: `python test_cdp_connection.py`
3. 查看 Electron 日志是否有错误

### 问题: CDP 连接失败

**解决**:
1. 确认 Electron 已启动
2. 访问 `http://localhost:9222` 查看 CDP 端口
3. 检查端口是否被占用: `lsof -i :9222`

### 问题: LLM API 调用失败

**解决**:
1. 检查 `.env` 文件是否存在
2. 验证 API Key 是否有效
3. 查看 Python 日志的错误信息

**更多**: 查看 [快速启动指南](./QUICK_START_UNIFIED.md) 的故障排查章节

---

## 📈 性能

- **首次启动**: 3-5 秒 (初始化 Electron + Python + 浏览器)
- **后续任务**: <1 秒响应,7-13 秒执行 (取决于任务复杂度)
- **内存占用**: ~600MB (Electron + Python + Chrome)
- **CPU 占用**: 中等 (仅任务执行时)

---

## 🗺️ 路线图

- [x] 基础 CDP 连接
- [x] 统一窗口界面
- [x] 任务队列机制
- [x] 实时日志显示
- [ ] 会话管理 (保存和加载)
- [ ] 多标签页支持
- [ ] 实时截图预览
- [ ] 语音控制
- [ ] 插件系统
- [ ] 应用打包和分发

---

## 🤝 贡献

欢迎贡献!请遵循以下步骤:

1. Fork 本仓库
2. 创建特性分支: `git checkout -b feature/amazing-feature`
3. 提交更改: `git commit -m 'Add amazing feature'`
4. 推送到分支: `git push origin feature/amazing-feature`
5. 提交 Pull Request

---

## 📄 许可证

MIT License - 详见 LICENSE 文件

---

## 💬 反馈

如果你觉得这个项目有用,请给个 ⭐ Star!

有任何问题或建议?欢迎 [提交 Issue](https://github.com/your-repo/issues)

---

## 🙏 致谢

- [Electron](https://www.electronjs.org/) - 强大的桌面应用框架
- [Playwright](https://playwright.dev/) - 优秀的浏览器自动化工具
- [browser_use](https://github.com/browser-use/browser-use) - AI Browser Agent 框架
- OpenAI / Google - 提供强大的 LLM

---

## 🎯 核心理念

> **"好的 AI Agent 应该给用户一种'它就在那儿等着我'的感觉,而不是每次都要临时开机。"**

这个项目正是这一理念的实践。我们相信,AI 工具应该:

- ⚡ **即时响应** - 无需等待
- 🎯 **专注体验** - 统一界面
- 🔄 **持续可用** - 随时待命
- 💪 **功能强大** - 无所不能

---

**立即体验"启动即合体"的魅力!** 🚀

```bash
cd electron-app && npm start
```

Have fun! 🎉
