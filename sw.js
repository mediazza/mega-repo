// Addicto.ca service worker: makes the site installable and keeps the pages you visited readable offline.
// Network first, so a published change shows right away when online. The admin (/gestion/) and the
// separate calculator app (/app/, its own worker) are left alone.
const CACHE = "addicto-site-v1";
const KEEP = 80;  // shortcut: pages kept offline, oldest dropped first; raise if people need more offline

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(["/", "/en/", "/assets/site.css", "/assets/site.js"])).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});

async function trim(c) {
  const keys = await c.keys();
  for (const k of keys.slice(0, Math.max(0, keys.length - KEEP))) await c.delete(k);
}

self.addEventListener("fetch", (e) => {
  const req = e.request, url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== location.origin || /^\/(gestion|app)\//.test(url.pathname)) return;
  e.respondWith(
    fetch(req)
      .then((r) => {
        if (r.ok && r.type === "basic") {
          const copy = r.clone();
          e.waitUntil(caches.open(CACHE).then((c) => c.put(req, copy).then(() => trim(c))));
        }
        return r;
      })
      .catch(() => caches.match(req, { ignoreSearch: true }).then((r) => r || (req.mode === "navigate"
        ? caches.match(url.pathname.startsWith("/en/") ? "/en/" : "/")
        : Response.error()))),
  );
});
