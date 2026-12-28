/* 冬日京阪 offline cache. Bump VERSION when images or icons change; the plan itself (index.html) is always fetched fresh when online. */
const VERSION = 'kx-v4';
const RUNTIME = 'kx-runtime';
const SHELL = ['./', 'index.html', 'manifest.webmanifest', 'hero.jpg', 'hero-s.jpg',
  'icon-192.png', 'icon-512.png', 'icon-180.png', 'favicon.png', 'share.jpg'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(
    keys.filter(k => k !== VERSION && k !== RUNTIME).map(k => caches.delete(k))
  )).then(() => self.clients.claim()));
});

const timeout = (ms, p) => Promise.race([p, new Promise((_, rej) => setTimeout(() => rej(new Error('timeout')), ms))]);

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const sameOrigin = url.origin === location.origin;
  const isPage = req.mode === 'navigate' || (sameOrigin && /\/(index\.html)?$/.test(url.pathname));

  if (isPage) {
    // Fresh plan when online (the weather updates daily), saved copy when offline or if the server has a hiccup.
    // A unique query skips GitHub's 10-minute CDN cache, so a plan change shows up at once.
    // Safari shows a blank page if a service worker answers a page load with a redirected response, so rebuild it.
    const clean = r => r.redirected ? r.blob().then(b => new Response(b, { status: r.status, statusText: r.statusText, headers: r.headers })) : r;
    const net = fetch(url.origin + url.pathname.replace(/\/fuyu-keihan$/, '/fuyu-keihan/') + '?fresh=' + Date.now(), { cache: 'no-store', credentials: 'same-origin' }).then(res => {
      if (!res.ok) throw new Error('HTTP ' + res.status);
      const copy = res.clone(); caches.open(VERSION).then(c => c.put('index.html', copy));
      return clean(res);
    });
    e.waitUntil(net.catch(() => {}));
    const saved = () => caches.match('index.html').then(r => r || caches.match('./')).then(r => r ? clean(r) : fetch(req).then(clean));
    e.respondWith(timeout(8000, net).catch(saved));
    return;
  }

  if (sameOrigin) {
    e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(res => {
      if (res.ok) { const copy = res.clone(); caches.open(VERSION).then(c => c.put(req, copy)); }
      return res;
    })));
    return;
  }

  // Web fonts and other outside files: use the saved copy, refresh it in the background.
  if (/fonts\.(googleapis|gstatic)\.com$/.test(url.hostname)) {
    e.respondWith(caches.open(RUNTIME).then(c => c.match(req).then(hit => {
      const net = fetch(req).then(res => { c.put(req, res.clone()); return res; }).catch(() => hit);
      return hit || net;
    })));
  }
});
