const { app, BrowserWindow, ipcMain, WebContentsView } = require('electron');
const path = require('path');
const { spawn } = require('child_process');

let mainWindow = null;
let pythonProcess = null;
let browserView = null;
const REMOTE_DEBUG_PORT = 9222;

// 🚀 启动即合体: 在 app 启动时就开启 remote debugging
app.commandLine.appendSwitch('remote-debugging-port', String(REMOTE_DEBUG_PORT));

function createWindow() {
  // Create main window (unified control panel + browser view)
  mainWindow = new BrowserWindow({
    width: 1400,
    height: 800,
    title: 'AI Browser Agent',
    icon: path.join(__dirname, process.platform === 'darwin' ? 'logo.icns' : 'logo.png'),
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      enableRemoteModule: false,
    },
  });

  // Load control panel on the left side
  mainWindow.loadFile(path.join(__dirname, 'index.html'));

  // Create WebContentsView (embedded browser) on the right side
  createBrowserView();

  // 窗口 resize 时自动调整 browserView 大小
  mainWindow.on('resize', resizeBrowserViewWithWindow);

  mainWindow.on('closed', () => {
    killPython();
    mainWindow = null;
    browserView = null;
  });

  // 🎯 启动即合体: 窗口创建后立即启动 Python 后端
  startPythonInStandbyMode();
}

function createBrowserView() {
  if (browserView) return;

  const { width, height } = mainWindow.getBounds();
  const panelWidth = 480;
  const browserWidth = width - panelWidth;
  const browserHeight = height;

  browserView = new WebContentsView({
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      enableRemoteModule: false,
      devTools: true,
    },
  });

  // Add the view to the window
  mainWindow.contentView.addChildView(browserView);

  // Position browser view to the right of control panel
  browserView.setBounds({
    x: panelWidth,
    y: 0,
    width: browserWidth,
    height: browserHeight,
  });

  // Load blank page initially (Python will navigate via CDP)
  browserView.webContents.loadURL('about:blank');

  // Log WebContents ID for Python to connect
  console.log(`[Electron] WebContents debugging ready on port ${REMOTE_DEBUG_PORT}`);
  console.log(`[Electron] WebContents ID:`, browserView.webContents.id);

  // Handle browser console messages
  browserView.webContents.on('console-message', (level, message, line, sourceId) => {
    console.log(`[Browser Console] ${message}`);
  });

  // Forward browser navigation events
  browserView.webContents.on('did-navigate', (event, url) => {
    console.log(`[Browser] Navigated to: ${url}`);
    sendToUI('browser-nav', { url });
  });
}

function resizeBrowserViewWithWindow() {
  if (!browserView || !mainWindow) return;

  const { width, height } = mainWindow.getContentBounds();
  const panelWidth = 480;
  const browserWidth = Math.max(0, width - panelWidth);

  browserView.setBounds({
    x: panelWidth,
    y: 0,
    width: browserWidth,
    height: height,
  });
}

// ---- Python Agent Process Management (统一版本) ----

function getPythonCmd() {
  const projectRoot = path.resolve(__dirname, '..');
  const venvPython = path.join(projectRoot, '.venv', 'bin', 'python');
  const agentScript = path.join(projectRoot, 'agent_server_cdp.py');
  
  return {
    cmd: venvPython,
    args: [agentScript],
    cwd: projectRoot,
  };
}

/**
 * 🚀 启动即合体: 启动 Python 后端并保持待命状态
 * Python 进程会连接到 Electron 的 CDP 端口,并等待任务
 */
function startPythonInStandbyMode() {
  if (pythonProcess) {
    console.log('[Main] Python already running');
    return;
  }

  const { cmd, args, cwd } = getPythonCmd();
  const env = {
    ...process.env,
    ELECTRON_CDP_URL: `http://localhost:${REMOTE_DEBUG_PORT}`,
    ELECTRON_DEBUG_PORT: REMOTE_DEBUG_PORT,
  };

  console.log('[Main] 🚀 Starting Python backend in standby mode...');
  sendToUI('agent-log', '[Electron] 🚀 Starting AI Agent backend...\n');

  let stdoutBuffer = '';
  const STATUS_PREFIX = '__STATUS__';

  pythonProcess = spawn(cmd, args, { cwd, env });

  pythonProcess.stdout.on('data', (data) => {
    stdoutBuffer += data.toString();
    // 按行拆分，处理不完整的行
    const lines = stdoutBuffer.split('\n');
    stdoutBuffer = lines.pop(); // 最后一段可能不完整，留在 buffer
    for (const line of lines) {
      if (line.startsWith(STATUS_PREFIX)) {
        // 结构化状态消息 → 单独 IPC 通道，不进日志
        try {
          const statusObj = JSON.parse(line.slice(STATUS_PREFIX.length));
          console.log('[Main] Status:', statusObj.status);
          sendToUI('agent-status', statusObj);
        } catch (e) {
          console.warn('[Main] Bad status JSON:', line);
        }
      } else {
        console.log('[Python]', line);
        sendToUI('agent-log', line + '\n');
      }
    }
  });

  pythonProcess.stderr.on('data', (data) => {
    const text = data.toString();
    console.error('[Python]', text);
    sendToUI('agent-log', { text, stream: 'stderr' });
  });

  pythonProcess.on('close', (code) => {
    console.log(`[Python] exited with code ${code}`);
    sendToUI('agent-done', { code });
    pythonProcess = null;
  });

  pythonProcess.on('error', (err) => {
    console.error('[Python] spawn error:', err);
    sendToUI('agent-log', { text: `[Error] ${err.message}\n`, stream: 'stderr' });
  });
}

/**
 * 发送任务给正在运行的 Python 后端
 * 通过 stdin 发送 JSON 格式的任务
 */
function sendTaskToPython(task) {
  if (!pythonProcess) {
    console.error('[Main] No Python process running!');
    sendToUI('agent-log', { text: '[Error] Backend not ready. Please wait...\n', stream: 'stderr' });
    return;
  }

  try {
    const taskJson = JSON.stringify({ type: 'task', task }) + '\n';
    pythonProcess.stdin.write(taskJson);
    console.log('[Main] Task sent to Python:', task);
  } catch (err) {
    console.error('[Main] Failed to send task:', err);
    sendToUI('agent-log', { text: `[Error] Failed to send task: ${err.message}\n`, stream: 'stderr' });
  }
}

function killPython() {
  if (pythonProcess) {
    pythonProcess.kill();
    pythonProcess = null;
  }
}

function sendToUI(channel, data) {
  try {
    if (mainWindow && !mainWindow.isDestroyed()) {
      mainWindow.webContents.send(channel, data);
    }
  } catch (e) {
    console.warn('[Main] sendToUI failed:', e.message);
  }
}

// ---- IPC Handlers ----

ipcMain.on('start-agent', (_event, task) => {
  console.log('[Main] Starting agent with task:', task);
  sendToUI('agent-log', `\n[Electron] 📋 Sending task to agent...\n`);
  
  // 🎯 启动即合体: 不重启 Python,而是发送任务给已运行的进程
  if (pythonProcess) {
    sendTaskToPython(task);
  } else {
    // 如果 Python 还没启动(不应该发生),先启动它
    console.warn('[Main] Python not running, starting now...');
    startPythonInStandbyMode();
    setTimeout(() => {
      sendTaskToPython(task);
    }, 2000);
  }
});

ipcMain.on('stop-agent', () => {
  console.log('[Main] Stopping agent');
  sendToUI('agent-log', '[Electron] ⚠️ Stopping agent...\n');

  if (pythonProcess) {
    try {
      // 先尝试优雅停止：通过 stdin 发送 stop 指令
      pythonProcess.stdin.write(JSON.stringify({ type: 'stop' }) + '\n');
    } catch (err) {
      console.error('[Main] Failed to send stop signal:', err);
    }
    // 强制停止：杀死进程并重新启动待命模式
    killPython();
    sendToUI('agent-log', '[Electron] Agent stopped. Restarting backend...\n');
    setTimeout(() => {
      startPythonInStandbyMode();
    }, 1000);
  }
});

ipcMain.on('toggle-always-on-top', () => {
  if (mainWindow) {
    const newState = !mainWindow.isAlwaysOnTop();
    mainWindow.setAlwaysOnTop(newState);
    console.log('[Main] Always on top:', newState);
  }
});

// ---- App Lifecycle ----

app.whenReady().then(() => {
  createWindow();
  
  // Remote debugging is already enabled via commandLine.appendSwitch
  // No additional setup needed for CDP
});

app.on('window-all-closed', () => {
  killPython();
  app.quit();
});
