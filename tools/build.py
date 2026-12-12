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
gf = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
      '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n')
assert src.count(gf) == 1, "Google Fonts preconnect lines not found"
src = src.replace(gf, "")
import re
src, n = re.subn(r'<link href="https://fonts\.googleapis\.com/css2\?[^"]*" rel="stylesheet">', '<link rel="stylesheet" href="fonts/fonts.css">', src)
assert n == 1, "Google Fonts stylesheet link not found"
built_at = __import__("datetime").datetime.now(__import__("datetime").timezone.utc).strftime("%b %d, %Y %H:%M UTC")
row_end = '<button class="sec" id="bDisc">Disclaimer</button>\n    </div>\n'
assert src.count(row_end) == 1, "settings row not found"
src = src.replace(row_end, row_end + f'    <p class="small" id="appVer">Version: {built_at}</p>\n')
sw = ("<style>#updBar{position:fixed;left:12px;right:12px;bottom:calc(12px + env(safe-area-inset-bottom));z-index:60;display:none;align-items:center;justify-content:space-between;gap:10px;padding:12px 14px;border-radius:12px;background:#3b4fd8;color:#fff;font:600 15px 'Red Hat Text',sans-serif;box-shadow:0 6px 24px rgba(0,0,0,.4)}#updBar button{height:40px;padding:0 14px;border-radius:8px;border:0;background:#fff;color:#0b1433;font-weight:700}</style>\n"
      "<div id=\"updBar\" role=\"status\"><span>A new version is ready.</span><button type=\"button\" id=\"updGo\">Update</button></div>\n"
      "<script>\nif ('serviceWorker' in navigator) {\n"
      "  /* Online, the app always loads the newest files. If a new version lands while it's open, offer a reload. Scores and history are kept. */\n"
      "  var hadCtl = !!navigator.serviceWorker.controller;\n"
      "  document.getElementById('updGo').addEventListener('click', function () { location.reload(); });\n"
      "  navigator.serviceWorker.addEventListener('controllerchange', function () { if (!hadCtl) { hadCtl = true; return; } document.getElementById('updBar').style.display = 'flex'; });\n"
      "  window.addEventListener('load', function () {\n"
      "    navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).then(function (reg) {\n"
      "      reg.update().catch(function () {});\n"
      "      document.addEventListener('visibilitychange', function () { if (!document.hidden) reg.update().catch(function () {}); });\n"
      "    }).catch(function () {});\n"
      "  });\n"
      "}\n</script>\n</body>")
assert src.count("</body>") == 1
src = src.replace("</body>", sw)
(root / "index.html").write_text(src, encoding="utf-8")
files = ["index.html", "privacy.html", "manifest.webmanifest", "icons/icon.svg", "icons/icon-180.png", "icons/icon-192.png", "icons/icon-512.png", "fonts/fonts.css", "fonts/RedHatDisplay.woff2", "fonts/RedHatText.woff2"]
h = hashlib.sha256(b"".join((root / f).read_bytes() for f in files)).hexdigest()[:8]
(root / "sw.js").write_text(f"""/* Offline support: caches the app so it runs with no signal. The cache name changes with every build. */
var CACHE = 'spy-chart-drill-{h}';
var FILES = {files!r};
self.addEventListener('install', function (e) {{ e.waitUntil(caches.open(CACHE).then(function (c) {{ return c.addAll(['./'].concat(FILES).map(function (u) {{ return new Request(u, {{ cache: 'reload' }}); }})); }}).then(function () {{ return self.skipWaiting(); }})); }});
self.addEventListener('activate', function (e) {{ e.waitUntil(caches.keys().then(function (keys) {{ return Promise.all(keys.filter(function (k) {{ return k !== CACHE; }}).map(function (k) {{ return caches.delete(k); }})); }}).then(function () {{ return self.clients.claim(); }})); }});
self.addEventListener('fetch', function (e) {{
  if (e.request.method !== 'GET') return;
  var url = new URL(e.request.url);
  if (url.origin !== location.origin) return;
  /* Network first: online launches always get the newest build; the cache is only for no signal. */
  e.respondWith(fetch(e.request, {{ cache: 'no-cache' }}).then(function (res) {{
    if (res.ok) {{ var copy = res.clone(); caches.open(CACHE).then(function (c) {{ c.put(e.request, copy); }}); }}
    return res;
  }}).catch(function () {{ return caches.match(e.request, {{ ignoreSearch: true }}).then(function (hit) {{ return hit || caches.match('./'); }}); }}));
}});
""", encoding="utf-8")
print("built", h)
