'use strict';
/* Launches the real app and checks it end to end. Run: xvfb-run -a electron --no-sandbox scripts/smoke.js (needs a display). */
const { app, BrowserWindow } = require('electron');
const fs = require('fs');
require('../main.js');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const results = [];
const ok = (name, pass, extra) => { results.push({ name, pass: !!pass, extra }); console.log((pass ? 'PASS ' : 'FAIL ') + name + (extra !== undefined ? ' -> ' + JSON.stringify(extra) : '')); };
async function waitFor(wc, expr, ms = 10000) { const t = Date.now(); while (Date.now() - t < ms) { try { if (await wc.executeJavaScript(expr)) return true; } catch (e) { /* page still loading */ } await sleep(200); } return false; }
async function load(win, page) { await win.loadURL('termkata://app/' + page); await sleep(300); }
app.whenReady().then(async () => {
    try {
        await sleep(1500);
        const win = BrowserWindow.getAllWindows()[0]; const wc = win.webContents;
        ok('window opened', !!win && win.getTitle().length > 0, win.getTitle());
        await waitFor(wc, "!!document.querySelector('header.header')");
        ok('home: shared header rendered', await wc.executeJavaScript("!!document.querySelector('site-header header.header') && document.querySelector('.brand-text').textContent==='TermKata'"));
        ok('home: nav links use the app origin', await wc.executeJavaScript("[...document.querySelectorAll('.nav-link')].every(a=>a.href.startsWith('termkata://app/'))"));
        ok('home: logo image loaded', await wc.executeJavaScript("document.querySelector('.logo-img').naturalWidth>0"));
        ok('home: localStorage works', await wc.executeJavaScript("(()=>{localStorage.setItem('termkata:t','1');return localStorage.getItem('termkata:t')==='1'})()"));
        ok('secure context (clipboard API available)', await wc.executeJavaScript('window.isSecureContext && !!navigator.clipboard'));
        await load(win, 'dev-essentials.html');
        const cards = await waitFor(wc, "document.querySelectorAll('.command-card').length>200", 12000);
        ok('dev-essentials: command cards rendered from bundled JSON', cards, await wc.executeJavaScript("document.querySelectorAll('.command-card').length"));
        ok('dev-essentials: verification badges rendered from verification.json', await waitFor(wc, "document.querySelectorAll('.verify-badge').length>150", 12000), await wc.executeJavaScript("document.querySelectorAll('.verify-badge').length"));
        ok('dev-essentials: common-errors lists present', await wc.executeJavaScript("document.querySelectorAll('.errors-box').length>150"));
        ok('dev-essentials: real captured output shown for run commands', await wc.executeJavaScript("document.querySelectorAll('.see-out').length>30"));
        ok('dev-essentials: platform filter bar present', await wc.executeJavaScript("document.querySelectorAll('.plat-btn').length===5"));
        await wc.executeJavaScript("(()=>{const i=document.getElementById('siteSearch');i.focus();i.value='docker';i.dispatchEvent(new Event('input'))})()");
        ok('search dropdown shows results', await waitFor(wc, "document.querySelectorAll('.tk-item').length>3", 6000), await wc.executeJavaScript("document.querySelectorAll('.tk-item').length"));
        await load(win, 'commands/port-in-use.html');
        ok('command page loads from a subfolder (header + assets)', await waitFor(wc, "!!document.querySelector('header.header') && document.querySelector('h1').textContent==='Find what is using a port'"));
        ok('command page: header links resolve to the app origin', await wc.executeJavaScript("[...document.querySelectorAll('.nav-link')].every(a=>a.href.startsWith('termkata://app/') && !a.href.includes('commands/index'))"));
        await load(win, 'verification.html');
        ok('verification page loads', await waitFor(wc, "document.querySelector('h1') && /verifies commands/.test(document.querySelector('h1').textContent)"));
        await load(win, 'about.html');
        ok('about page explains the name change', await waitFor(wc, "document.body.innerText.includes('formerly the OneXp Mobile Devs Command Toolkit')"));
        await load(win, 'commands/');
        ok('commands index (folder URL) loads', await waitFor(wc, "document.querySelector('h1') && /All \\d+ TermKata commands/.test(document.querySelector('h1').textContent)"));
        await load(win, 'does-not-exist.html');
        ok('missing page does not crash the app', !win.isDestroyed());
        await load(win, 'index.html'); await sleep(800);
        fs.writeFileSync(process.env.SMOKE_SHOT || '/tmp/electron-smoke.png', (await win.webContents.capturePage()).toPNG());
    } catch (e) { ok('smoke test threw: ' + e.message, false); }
    const failed = results.filter((r) => !r.pass).length;
    console.log(`\n${results.length - failed}/${results.length} checks passed`);
    app.exit(failed ? 1 : 0);
});
