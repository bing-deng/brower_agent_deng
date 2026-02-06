const { app, BrowserWindow, ipcMain } = require('electron');
const path = require('path');
const { spawn } = require('child_process');

let mainWindow = null;
let pythonProcess = null;

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 480,
    height: 700,
    title: 'AI Browser Agent',
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
    },
  });

  mainWindow.loadFile(path.join(__dirname, 'index.html'));

  mainWindow.on('closed', () => {
    killPython();
    mainWindow = null;
  });
}

// ---- Python Agent Process Management ----

function getPythonCmd() {
  const projectRoot = path.resolve(__dirname, '..');
  return {
    cmd: 'uv',
    args: ['run', 'python', path.join(projectRoot, 'agent_server.py')],
    cwd: projectRoot,
  };
}

function startPython(task) {
  killPython();

  const { cmd, args, cwd } = getPythonCmd();
  const env = { ...process.env, AGENT_TASK: task };

  pythonProcess = spawn(cmd, args, { cwd, env });

  pythonProcess.stdout.on('data', (data) => {
    const text = data.toString();
    console.log('[Python]', text);
    sendToUI('agent-log', text);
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
  sendToUI('agent-log', `Starting agent...\n`);
  startPython(task);
});

ipcMain.on('stop-agent', () => {
  console.log('[Main] Stopping agent');
  killPython();
  sendToUI('agent-log', 'Agent stopped.\n');
});

ipcMain.on('toggle-always-on-top', () => {
  if (mainWindow) {
    const newState = !mainWindow.isAlwaysOnTop();
    mainWindow.setAlwaysOnTop(newState);
    console.log('[Main] Always on top:', newState);
  }
});

// ---- App Lifecycle ----

app.whenReady().then(createWindow);

app.on('window-all-closed', () => {
  killPython();
  app.quit();
});
