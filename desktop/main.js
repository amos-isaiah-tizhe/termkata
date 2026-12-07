'use strict';
const { app, BrowserWindow, Menu, protocol, shell } = require('electron');
const fs = require('fs');
const path = require('path');
const { resolveRequest, mimeFor } = require('./lib/serve');

const SCHEME = 'termkata';
const HOST = 'app';
const ROOT = path.join(__dirname, 'app');
const SITE = 'https://termkata.onexportalhq.com';
const REPO = 'https://github.com/amos-isaiah-tizhe/onexpcmdtoolkits';
const url = (page) => `${SCHEME}://${HOST}/${page}`;
let win = null;

// The bundled site is served from a custom, secure origin so fetch(), localStorage and the clipboard API work offline.
protocol.registerSchemesAsPrivileged([{ scheme: SCHEME, privileges: { standard: true, secure: true, supportFetchAPI: true, corsEnabled: true } }]);

const isInternal = (u) => { try { const x = new URL(u); return x.protocol === `${SCHEME}:` && x.host === HOST; } catch (e) { return false; } };
const openExternal = (u) => { if (/^https?:\/\//i.test(u)) shell.openExternal(u); };

function buildMenu() {
    const go = (label, page) => ({ label, click: () => win && win.loadURL(url(page)) });
    return Menu.buildFromTemplate([
        { label: 'File', submenu: [go('Home', 'index.html'), { label: 'Reload', accelerator: 'CmdOrCtrl+R', click: () => win && win.reload() }, { type: 'separator' }, { role: 'quit' }] },
        { label: 'Edit', submenu: [{ role: 'undo' }, { role: 'redo' }, { type: 'separator' }, { role: 'cut' }, { role: 'copy' }, { role: 'paste' }, { role: 'selectAll' }] },
        { label: 'Go', submenu: [go('Termux', 'termux-ops.html'), go('Git', 'git-termux.html'), go('Dev Essentials', 'dev-essentials.html'), go('All commands', 'commands/index.html'), go('About TermKata', 'about.html')] },
        { label: 'View', submenu: [{ role: 'zoomIn' }, { role: 'zoomOut' }, { role: 'resetZoom' }, { type: 'separator' }, { role: 'togglefullscreen' }].concat(app.isPackaged ? [] : [{ type: 'separator' }, { role: 'toggleDevTools' }]) },
        { label: 'Help', submenu: [{ label: 'TermKata website', click: () => openExternal(SITE + '/') }, { label: 'Report an issue', click: () => openExternal(REPO + '/issues') }, { label: 'Download the latest version', click: () => openExternal(REPO + '/releases/latest') }] }
    ]);
}

function createWindow() {
    win = new BrowserWindow({
        width: 1280, height: 840, minWidth: 420, minHeight: 560, show: false, backgroundColor: '#101418', title: 'TermKata', autoHideMenuBar: true,
        icon: path.join(__dirname, 'build', 'icon.png'),
        webPreferences: { contextIsolation: true, nodeIntegration: false, sandbox: true, spellcheck: false, devTools: !app.isPackaged }
    });
    win.on('page-title-updated', (e) => e.preventDefault());   // keep the window title as "TermKata" instead of each page's long SEO title
    win.once('ready-to-show', () => win.show());
    win.webContents.setWindowOpenHandler(({ url: u }) => { if (isInternal(u)) return { action: 'allow' }; openExternal(u); return { action: 'deny' }; });
    win.webContents.on('will-navigate', (e, u) => { if (!isInternal(u)) { e.preventDefault(); openExternal(u); } });
    win.on('closed', () => { win = null; });
    win.loadURL(url('index.html'));
}

if (!app.requestSingleInstanceLock()) {
    app.quit();
} else {
    app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });
    app.whenReady().then(() => {
        app.setAppUserModelId('com.onexportal.termkata');
        protocol.handle(SCHEME, (request) => {
            const file = resolveRequest(request.url, ROOT);
            if (!file) return new Response('Not found', { status: 404, headers: { 'content-type': 'text/plain' } });
            return new Response(fs.readFileSync(file), { headers: { 'content-type': mimeFor(file) } });
        });
        Menu.setApplicationMenu(buildMenu());
        createWindow();
        app.on('activate', () => { if (BrowserWindow.getAllWindows().length === 0) createWindow(); });
    });
    app.on('window-all-closed', () => { if (process.platform !== 'darwin') app.quit(); });
}
