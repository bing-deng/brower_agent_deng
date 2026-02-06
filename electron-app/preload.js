const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('agent', {
  start: (task) => ipcRenderer.send('start-agent', task),
  stop: () => ipcRenderer.send('stop-agent'),
  navigate: (url) => ipcRenderer.send('navigate', url),
  toggleAlwaysOnTop: () => ipcRenderer.send('toggle-always-on-top'),
  onLog: (callback) => ipcRenderer.on('agent-log', (_e, data) => callback(data)),
  onStatus: (callback) => ipcRenderer.on('agent-status', (_e, data) => callback(data)),
  onDone: (callback) => ipcRenderer.on('agent-done', (_e, data) => callback(data)),
});
