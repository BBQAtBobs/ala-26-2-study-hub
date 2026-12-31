/* Study Hub service worker. Nobody has to install anything: the first visit saves a copy of the app and
   its data in the background, so later visits open fast and still work with weak or no signal.
   Pages and data are fetched fresh whenever the network answers, so edits show up right away.
   Map tiles are left to the browser's normal cache. */
const CACHE = 'hub-v1';
const CORE = ['./', 'index.html', 'data/stations.json', 'data/places.json', 'data/geo.json', 'data/district.json', 'data/skills.json', 'data/files.json',
  'manifest.webmanifest', 'fonts/fonts.css', 'icons/favicon.svg',
  ...['barlow-400', 'barlow-500', 'barlow-600', 'barlow-semi-condensed-500', 'barlow-semi-condensed-600', 'barlow-semi-condensed-700'].map(f => `fonts/${f}.woff2`)];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil((async () => {
    for (const k of await caches.keys()) if (k !== CACHE) await caches.delete(k);
    await self.clients.claim();
  })());
});

// Station photos (about 2 MB) come down after the page has settled, one at a time, and only the ones not saved yet.
// The scanned skill sheet pages and PDFs are 25 MB, so those are saved as you open them, not up front.
self.addEventListener('message', e => {
  if (e.data !== 'photos') return;
  e.waitUntil((async () => {
    const c = await caches.open(CACHE), d = await (await caches.match('data/stations.json')).json();
    for (const s of d.stations) {
      const u = s.photo && s.photo.src; if (!u || await c.match(u)) continue;
      try { const r = await fetch(u); if (r.ok) await c.put(u, r); } catch (err) { return; }
    }
  })().catch(() => {}));
});

const save = (req, res) => {
  if (res && res.ok && res.type === 'basic') { const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); }
  return res;
};

// Network first, with a time limit: fresh when online, the saved copy when the network is slow or gone.
async function fresh(e, req) {
  const cached = () => caches.match(req, { ignoreSearch: true })
    .then(r => r || (req.mode === 'navigate' ? caches.match('index.html') : undefined));
  const net = fetch(req).then(r => save(req, r));
  e.waitUntil(net.catch(() => {}));
  const slow = new Promise(res => setTimeout(res, 2500)).then(cached);
  try {
    const r = await Promise.race([net, slow]);
    if (r) return r;
    return await net;
  } catch (err) {
    const c = await cached();
    if (c) return c;
    throw err;
  }
}

// Saved copy first (photos, skill sheet pages), refreshed in the background.
async function saved(e, req) {
  const c = await caches.match(req);
  const net = fetch(req).then(r => save(req, r));
  if (c) { e.waitUntil(net.catch(() => {})); return c; }
  return net;
}

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const u = new URL(req.url);
  if (u.origin !== location.origin) return;
  const p = u.pathname;
  if (req.mode === 'navigate' || p.endsWith('/') || p.endsWith('.html') || p.endsWith('.json') || p.endsWith('.webmanifest') || p.endsWith('.js') || p.endsWith('.css')) {
    e.respondWith(fresh(e, req));
  } else if (/\.(jpe?g|png|webp|svg|pdf|woff2)$/i.test(p)) {
    e.respondWith(saved(e, req));
  }
});
