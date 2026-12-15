// Service worker for offline use (producers in areas with no/poor connectivity).
//
// Bump CACHE_VERSION any time app.js/styles.css/index.html change -- this is
// also what drives the "a new version is available" banner in app.js. The
// two PRECACHE_URLS entries below that carry a `?v=` must be kept in sync
// with the same query string currently in index.html (see its <link>/<script>
// tags) so the very first offline-capable install grabs the right files.
const CACHE_VERSION = "sdwheat-v65";

const PRECACHE_URLS = [
  "./",
  "./index.html",
  "./app.js?v=65",
  "./styles.css?v=65",
  "./manifest.json",
  "./icons/icon-192.png",
  "./icons/icon-512.png",
  "./icons/icon-512-maskable.png",
  "./icons/apple-touch-icon.png",
  // Data files: these have no version query string, so they're always
  // requested at the same URL and this list never needs to change for a
  // normal data refresh -- the network-first fetch handler below keeps
  // them fresh whenever the device is online, and falls back to whatever
  // was last cached when it isn't.
  "./site_data.json",
  "./disease_id_guide.json",
  "./fertility_guide.json",
  "./fungicide_guide_2026.json",
  "./herbicide_guide_2026.json",
  "./pest_guide_2026.json",
  "./planting_guide.json",
  "./wheat_growth_stages.json",
  "./crop_budget_2026.json",
  "./weed_images.json",
  "./grain_bids.json",
  "./kc_wheat_futures.json",
  "./sd_elevators.json",
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_VERSION).then((cache) =>
      // Precache best-effort: one missing/failed file (e.g. a slow market
      // JSON) should not abort install of the rest of the offline app.
      Promise.allSettled(PRECACHE_URLS.map((url) => cache.add(url)))
    )
  );
  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE_VERSION).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  // Only same-origin GETs: let third-party requests (map tiles, Leaflet CDN,
  // Yahoo Finance) go straight to the network untouched -- those aren't part
  // of the offline guarantee and shouldn't be cached here.
  if (req.method !== "GET" || new URL(req.url).origin !== self.location.origin) return;

  event.respondWith(
    fetch(req)
      .then((res) => {
        const copy = res.clone();
        caches.open(CACHE_VERSION).then((cache) => cache.put(req, copy));
        return res;
      })
      .catch(() => caches.match(req).then((cached) => cached || caches.match("./index.html")))
  );
});

self.addEventListener("message", (event) => {
  if (event.data === "skipWaiting") self.skipWaiting();
});
