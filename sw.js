const CACHE_NAME = 'kdrama-forest-v2';
const CORE_ASSETS = [
  '/',
  '/forest/',
  '/catalog/',
  '/archive/',
  '/rankings/',
  '/creators/',
  '/theater/',
  '/me/',
  '/assets/style.css',
  '/assets/i18n-dict.js',
  '/assets/i18n.js',
  '/assets/yt-lite.js',
  '/assets/app.js',
  '/assets/journal.js',
  '/assets/forest.js',
  '/assets/personalize.js',
  '/assets/creators.js',
  '/assets/pwa.js',
  '/data/search_index.json'
];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(CORE_ASSETS)).catch(() => {})
  );
  self.skipWaiting();
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET') return;
  const url = new URL(e.request.url);
  if (url.origin !== self.location.origin) return;
  e.respondWith(
    fetch(e.request)
      .then((res) => {
        const clone = res.clone();
        caches.open(CACHE_NAME).then((c) => c.put(e.request, clone)).catch(() => {});
        return res;
      })
      .catch(() => caches.match(e.request))
  );
});
