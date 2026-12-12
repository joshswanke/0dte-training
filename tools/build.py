"""Turn the single-file drill page into this hosted app: adds the manifest, icons and offline worker."""
import hashlib, pathlib, sys
root = pathlib.Path(__file__).resolve().parent.parent
src = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
head = ('<link rel="manifest" href="manifest.webmanifest">\n'
        '<link rel="icon" href="icons/icon.svg" type="image/svg+xml">\n'
        '<link rel="apple-touch-icon" href="icons/icon-180.png">\n')
anchor = '<meta name="theme-color" content="#0b1433">\n'
assert src.count(anchor) == 1, "theme-color meta not found"
src = src.replace(anchor, anchor + head)
sw = ("<script>\nif ('serviceWorker' in navigator) {\n"
      "  window.addEventListener('load', function () { navigator.serviceWorker.register('sw.js').catch(function () {}); });\n"
      "  /* A new version installed: reload once so you're on it. Scores and history are kept. */\n"
      "  var reloaded = false;\n"
      "  navigator.serviceWorker.addEventListener('controllerchange', function () { if (reloaded) return; reloaded = true; location.reload(); });\n"
      "}\n</script>\n</body>")
assert src.count("</body>") == 1
src = src.replace("</body>", sw)
(root / "index.html").write_text(src, encoding="utf-8")
files = ["index.html", "manifest.webmanifest", "icons/icon.svg", "icons/icon-180.png", "icons/icon-192.png", "icons/icon-512.png"]
h = hashlib.sha256(b"".join((root / f).read_bytes() for f in files)).hexdigest()[:8]
(root / "sw.js").write_text(f"""/* Offline support: caches the app so it runs with no signal. The cache name changes with every build. */
var CACHE = 'spy-chart-drill-{h}';
var FILES = {files!r};
self.addEventListener('install', function (e) {{ e.waitUntil(caches.open(CACHE).then(function (c) {{ return c.addAll(['./'].concat(FILES)); }}).then(function () {{ return self.skipWaiting(); }})); }});
self.addEventListener('activate', function (e) {{ e.waitUntil(caches.keys().then(function (keys) {{ return Promise.all(keys.filter(function (k) {{ return k !== CACHE; }}).map(function (k) {{ return caches.delete(k); }})); }}).then(function () {{ return self.clients.claim(); }})); }});
self.addEventListener('fetch', function (e) {{
  if (e.request.method !== 'GET') return;
  var url = new URL(e.request.url);
  /* Fonts: keep a copy the first time, so the page looks the same offline. */
  if (url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com') {{
    e.respondWith(caches.match(e.request).then(function (hit) {{ return hit || fetch(e.request).then(function (res) {{ var copy = res.clone(); caches.open(CACHE).then(function (c) {{ c.put(e.request, copy); }}); return res; }}); }}));
    return;
  }}
  if (url.origin !== location.origin) return;
  /* Network first: online launches always get the newest build; the cache is only for no signal. */
  e.respondWith(fetch(e.request, {{ cache: 'no-cache' }}).then(function (res) {{
    if (res.ok) {{ var copy = res.clone(); caches.open(CACHE).then(function (c) {{ c.put(e.request, copy); }}); }}
    return res;
  }}).catch(function () {{ return caches.match(e.request, {{ ignoreSearch: true }}).then(function (hit) {{ return hit || caches.match('./'); }}); }}));
}});
""", encoding="utf-8")
print("built", h)
