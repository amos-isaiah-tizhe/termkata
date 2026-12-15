/* TermKata — Service Worker
 * Strategy:
 *  - Precache the app shell (HTML, CSS, JS, data, icons) on install
 *  - NetworkFirst for HTML navigations (fresh when online, cache when offline)
 *  - CacheFirst for same-origin static assets (css/js/json/img/fonts)
 *  - Falls back to /offline.html if a navigation fails and isn't cached
 */
const VERSION = 'v1.22.0';
const STATIC_CACHE = `termkata-static-${VERSION}`;
const RUNTIME_CACHE = `termkata-runtime-${VERSION}`;

const PRECACHE_URLS = [
  '/',
  '/index.html',
  '/termux-ops.html',
  '/git-termux.html',
  '/offline.html',
  '/manifest.webmanifest',
  '/assets/css/git-styles.css',
  '/assets/css/toolkit.css',
  '/assets/js/tour.js',
  '/assets/js/header.js',
  '/assets/js/search.js',
  '/assets/css/search.css',
  '/img/install-qr.svg',
  '/install.html',
  '/about.html',
  '/assets/js/install.js',
  '/assets/js/static.js',
  '/assets/css/pages.css',
  '/assets/css/header.css',
  '/assets/css/theme.css',
  '/assets/js/theme.js',
  '/dev-essentials.html',
  '/assets/data/commands-desktop.json',
  '/assets/data/verification.json',
  '/assets/js/scripts.js',
  '/assets/data/commands-termux.json',
  '/assets/data/commands-git.json',
  '/img/favicon.png',
  '/img/favicon.svg',
  '/img/icon-maskable-512.png',
  '/img/logo.png',
  '/img/icon-192.png',
  '/img/icon-512.png',
  '/img/apple-touch-icon.png'
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(STATIC_CACHE).then((cache) => Promise.allSettled(PRECACHE_URLS.map((u) => cache.add(u))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(
        keys.filter((k) => k !== STATIC_CACHE && k !== RUNTIME_CACHE)
            .map((k) => caches.delete(k))
      )
    ).then(() => self.clients.claim())
  );
});

// Netlify's Pretty URLs turns links like install.html into /install. The precache stores the .html name, so map between them.
function altFor(url) {
  const p = url.pathname;
  if (p.endsWith('/')) return p + 'index.html';
  return /\.[a-z0-9]+$/i.test(p) ? null : p + '.html';
}

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;

  const url = new URL(req.url);
  const sameOrigin = url.origin === self.location.origin;

  // HTML navigations: network-first, fall back to cache, then offline page
  if (req.mode === 'navigate') {
    event.respondWith(
      fetch(req)
        .then((res) => {
          const copy = res.clone();
          caches.open(RUNTIME_CACHE).then((c) => c.put(req, copy));
          return res;
        })
        .catch(() =>
          caches.match(req).then((cached) => {
            if (cached) return cached;
            const alt = altFor(url);
            return (alt ? caches.match(alt) : null).then((hit) => hit || caches.match('/offline.html'));
          })
        )
    );
    return;
  }

  // Same-origin static assets: cache-first
  if (sameOrigin) {
    event.respondWith(
      caches.match(req).then((cached) => {
        return cached || fetch(req).then((res) => {
          const copy = res.clone();
          caches.open(RUNTIME_CACHE).then((c) => c.put(req, copy));
          return res;
        }).catch(() => cached);
      })
    );
    return;
  }

  // Cross-origin (fonts, font-awesome CDN): stale-while-revalidate
  event.respondWith(
    caches.match(req).then((cached) => {
      const network = fetch(req).then((res) => {
        const copy = res.clone();
        caches.open(RUNTIME_CACHE).then((c) => c.put(req, copy));
        return res;
      }).catch(() => cached);
      return cached || network;
    })
  );
});
