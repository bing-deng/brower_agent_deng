# 统一窗口部署检查清单

## 阶段 1：环境准备 ✅

- [x] Node.js 已安装
- [x] Python 环境已配置
- [x] Electron 项目已创建
- [x] 原 UI 界面已完成

## 阶段 2：Electron 升级（已完成）✅

### main.js 改动
- [x] 导入 `WebContentsView`
- [x] 设置窗口大小 1400×800
- [x] 创建 `createBrowserView()` 函数
- [x] 初始化 WebContentsView（右侧 920px）
- [x] 传递环境变量 `ELECTRON_DEBUG_PORT` 和 `ELECTRON_WEB_CONTENTS_ID`
- [x] 添加 `resizeBrowserViewWithWindow()` 函数
- [x] 更新 `app.whenReady()` 启用远程调试

### index.html 改动
- [x] 修改 `body` 宽度为 480px
- [x] 保留所有 UI 功能（日志、快捷键等）

### 配置验证
- [x] main.js 代码审查通过
- [x] index.html 语法检查通过

## 阶段 3：本地测试 ⏳ (待完成)

### 启动测试
- [ ] 在终端运行 `cd electron-app && npm start`
- [ ] 确认 1400×800 窗口出现
- [ ] 左侧显示控制面板
- [ ] 右侧显示空白页面
- [ ] 控制台输出："[Electron] WebContents debugging ready on port 9222"

### 窗口功能测试
- [ ] 窗口可正常拖拽
- [ ] 可调整窗口大小
- [ ] 最小化/最大化正常工作
- [ ] 关闭窗口无异常

## 阶段 4：Python 后端升级 ⏳ (待完成)

### 依赖安装
- [ ] 运行 `pip install pyppeteer` (或 `pip install playwright`)
- [ ] 验证安装成功：`python -c "import pyppeteer; print(pyppeteer.__version__)"`

### agent_server.py 改动
- [ ] 添加导入：`from pyppeteer import connect`
- [ ] 添加导入：`import os`
- [ ] 移除：`browser = await launch(...)`
- [ ] 添加 CDP 连接逻辑：
  ```python
  debug_port = os.getenv('ELECTRON_DEBUG_PORT', '9222')
  browser = await connect({
      'browserWSEndpoint': f'ws://localhost:{debug_port}'
  })
  ```
- [ ] 获取页面对象：
  ```python
  pages = await browser.pages()
  page = pages[0] if pages else await browser.newPage()
  ```
- [ ] 测试 `page.goto(url)` 功能
- [ ] 添加错误处理（CDP 连接失败时的 fallback）

### 代码审查
- [ ] 没有语法错误
- [ ] 环境变量读取正确
- [ ] 日志输出格式一致
- [ ] 错误处理完善

## 阶段 5：端到端集成测试 ⏳ (待完成)

### 启动流程
1. [ ] 打开终端 1：`cd electron-app && npm start`
2. [ ] 等待 Electron 窗口出现
3. [ ] 打开终端 2 观察主进程日志
4. [ ] 确认控制面板和空白页面都可见

### UI 交互
- [ ] 可在左侧填写任务
- [ ] 任务预设下拉框可用
- [ ] 字符计数器工作
- [ ] 清除日志按钮有效

### Agent 执行
- [ ] 点击 "Start Agent"
- [ ] Python 进程成功启动
- [ ] 左侧日志开始显示（黄色）
- [ ] 右侧浏览器开始加载页面
- [ ] 可观察到实时导航

### 日志输出
- [ ] 彩色日志正确显示
  - [ ] 青色：[Agent] 前缀
  - [ ] 蓝色背景：Action 行
  - [ ] 橙色：stderr 消息
  - [ ] 红色：ERROR 信息
  - [ ] 绿色：=== RESULT === 块
- [ ] 计时器正常运行
- [ ] 自动滚动工作
- [ ] "Scroll to Bottom" 按钮在需要时出现

### 浏览器功能
- [ ] 页面在右侧正确渲染
- [ ] 可以看到：
  - [ ] 页面加载进度
  - [ ] 最终内容显示
  - [ ] 链接、文本清晰可读

### 完成流程
- [ ] 任务执行完成
- [ ] "=== RESULT ===" 块出现
- [ ] "Copy Result" 按钮显示
- [ ] 点击可复制结果
- [ ] 状态显示为 "Done"（绿色）

## 阶段 6：性能验证 ⏳ (待完成)

### 启动时间测量
- [ ] 记录 `npm start` 到窗口出现的时间（目标：<3s）
- [ ] 记录 Python 启动到首次日志的时间（目标：<1s）
- [ ] 记录 CDP 连接到首次导航的时间（目标：<0.5s）

### 内存占用测试
- [ ] 打开活动监视器
- [ ] 记录初始内存使用（目标：Electron + Python < 300MB）
- [ ] 执行任务过程中监控内存变化
- [ ] 任务完成后检查是否正常释放

### CPU 使用率
- [ ] 执行期间 CPU 占用正常（<30%）
- [ ] 完成后 CPU 占用回到空闲（<5%）

## 阶段 7：功能完整性 ⏳ (待完成)

### 左侧面板功能
- [ ] 标题显示"AI Browser Agent"
- [ ] 状态指示器（动画圆点）正常
- [ ] 计时器显示（M:SS 格式）
- [ ] 任务输入框可编辑
- [ ] 预设下拉框有 4 个选项：
  - [ ] Hacker News Top 5
  - [ ] Google Search
  - [ ] Wikipedia Search
  - [ ] Weather Forecast
- [ ] Start/Stop 按钮状态正确
- [ ] 快捷键提示显示
- [ ] 日志清除按钮有效
- [ ] 向上滚动时"Scroll to Bottom"出现
- [ ] 任务完成时"Copy Result"出现
- [ ] 字符计数器显示正确

### 右侧浏览器功能
- [ ] WebContentsView 正常渲染
- [ ] 可以加载 HTTP/HTTPS 页面
- [ ] 可执行 JavaScript
- [ ] 可进行点击、输入等交互

### 快捷键功能
- [ ] Cmd+Enter (Mac) 或 Ctrl+Enter (Windows) 启动 Agent
- [ ] Escape 停止 Agent（立即更新状态）
- [ ] 快捷键提示在按钮上显示

### 窗口功能
- [ ] Pin 按钮切换窗口置顶
- [ ] 窗口大小调整时，浏览器视图自动调整
- [ ] 窗口最小化/最大化正常
- [ ] 关闭窗口时 Python 进程被清理

## 阶段 8：错误处理和恢复 ⏳ (待完成)

### 异常场景
- [ ] CDP 连接超时时的处理
- [ ] Python 进程崩溃时的提示
- [ ] 页面加载失败时的显示
- [ ] 网络错误时的日志

### 恢复能力
- [ ] 停止 Agent 后可重新启动
- [ ] 可清除日志重新开始
- [ ] 关闭再打开窗口正常工作

## 阶段 9：文档和交接 ✅

- [x] QUICK_START_UNIFIED_WINDOW.md 已创建
- [x] UNIFIED_WINDOW_IMPLEMENTATION.md 已创建
- [x] agent_server_cdp_template.py 已创建
- [x] OLD_VS_NEW_COMPARISON.md 已创建
- [x] IMPLEMENTATION_SUMMARY.md 已创建
- [x] QUICK_REFERENCE_CARD.md 已创建
- [ ] 在 README.md 中添加新架构说明

## 阶段 10：部署上线 ⏳ (待完成)

### 代码整理
- [ ] 删除 agent_server_cdp_template.py（或保留作为参考）
- [ ] agent_server.py 最终版本已审查
- [ ] main.js 和 index.html 代码已格式化
- [ ] 没有调试代码（console.log 等）

### 版本控制
- [ ] 创建新分支（如 `feature/unified-window`）
- [ ] 提交所有改动
- [ ] 创建 Pull Request
- [ ] 代码审查通过
- [ ] 合并到 main 分支

### 最终测试
- [ ] 在干净的环境中完整测试一遍
- [ ] 在 macOS 上测试
- [ ] 在 Windows 上测试（如果需要）
- [ ] 在 Linux 上测试（如果需要）

### 发布
- [ ] 更新版本号
- [ ] 生成 Release Notes
- [ ] 打包应用
- [ ] 推送到生产环境

## 检查清单总结

### 完成度统计
- ✅ 已完成：阶段 1-3, 9 (Electron 升级)
- ⏳ 待完成：阶段 4-8, 10 (Python 后端和测试)

### 关键路径
```
Python 后端升级 (4)
        ↓
本地测试 (5-6)
        ↓
功能验证 (7)
        ↓
错误处理 (8)
        ↓
部署上线 (10)
```

### 预计时间
- Python 升级：20-30 分钟
- 本地测试：30-45 分钟
- 功能验证：30-60 分钟
- 错误处理：15-30 分钟
- 部署：10-20 分钟
- **总计**：2-3 小时

## 🎯 行动项

1. **立即**：使用 agent_server_cdp_template.py 参考代码更新 agent_server.py
2. **10分钟内**：运行 `npm start` 确认 1400×800 窗口
3. **30分钟内**：测试 CDP 连接和浏览器渲染
4. **1小时内**：完整的端到端测试
5. **2小时内**：所有功能验证完成

## 📞 疑难排查

如果卡住，检查：
1. Electron 窗口是否显示 1400×800
2. Python 日志中是否有"Connected to Electron"
3. 右侧浏览器是否显示内容（不是空白）
4. 环境变量是否被正确传递

更详细的排查步骤见各个文档中的 Q&A 部分。

---

祝部署顺利！🚀
