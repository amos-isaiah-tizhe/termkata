'use strict';
/* Copies the website (from the repo root) into desktop/app so it can be bundled. Run automatically by `npm run dist`. */
const fs = require('fs');
const path = require('path');
const repo = path.resolve(__dirname, '..', '..');
const dest = path.resolve(__dirname, '..', 'app');
fs.rmSync(dest, { recursive: true, force: true });
fs.mkdirSync(dest, { recursive: true });
const dirs = ['assets', 'img', 'commands'];
const files = fs.readdirSync(repo).filter((f) => f.endsWith('.html') || f === 'manifest.webmanifest');
for (const f of files) fs.copyFileSync(path.join(repo, f), path.join(dest, f));
for (const d of dirs) if (fs.existsSync(path.join(repo, d))) fs.cpSync(path.join(repo, d), path.join(dest, d), { recursive: true, filter: (s) => !s.endsWith('.bak') });
const count = (p) => fs.readdirSync(p, { withFileTypes: true }).reduce((n, e) => n + (e.isDirectory() ? count(path.join(p, e.name)) : 1), 0);
console.log(`copied site into desktop/app: ${count(dest)} files`);
