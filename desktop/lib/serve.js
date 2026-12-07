'use strict';
/* Maps a termkata://app/... request to a file inside the bundled site. Pure functions, unit-tested in scripts/test-serve.js. */
const fs = require('fs');
const path = require('path');

const MIME = {
    '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json; charset=utf-8',
    '.webmanifest': 'application/manifest+json', '.svg': 'image/svg+xml', '.png': 'image/png', '.ico': 'image/x-icon', '.txt': 'text/plain; charset=utf-8',
    '.xml': 'application/xml; charset=utf-8', '.woff2': 'font/woff2', '.woff': 'font/woff', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp'
};

function resolveRequest(rawUrl, root) {
    let pathname;
    try { pathname = decodeURIComponent(new URL(rawUrl).pathname); } catch (e) { return null; }
    if (pathname === '' || pathname.endsWith('/')) pathname += 'index.html';
    const file = path.normalize(path.join(root, pathname));
    if (file !== root && !file.startsWith(root + path.sep)) return null;            // block ../ traversal
    if (fs.existsSync(file) && fs.statSync(file).isDirectory()) { const idx = path.join(file, 'index.html'); return fs.existsSync(idx) ? idx : null; }
    if (fs.existsSync(file)) return file;
    return fs.existsSync(file + '.html') ? file + '.html' : null;                   // /about -> about.html
}
const mimeFor = (file) => MIME[path.extname(file).toLowerCase()] || 'application/octet-stream';
module.exports = { resolveRequest, mimeFor };
