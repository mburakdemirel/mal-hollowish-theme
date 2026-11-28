"""Live preview server: serves preview/ with the current hollowish.css swapped in, and hot-reloads on change.

Usage: python3 serve.py [port]   (default 8765)
Editing hollowish.css swaps the theme in place (scroll and tab kept); editing preview/index.html reloads the page.
"""

import html
import http.server
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
PREVIEW = ROOT / "preview"
CSS = ROOT / "hollowish.css"
PAGE = PREVIEW / "index.html"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765

CLIENT = """<script>
(() => {
  let v = null;
  setInterval(async () => {
    try {
      const r = await fetch('/__version', { cache: 'no-store' });
      const n = await r.json();
      if (v && n.page !== v.page) return location.reload();
      if (v && n.css !== v.css) {
        const css = await (await fetch('/hollowish.css', { cache: 'no-store' })).text();
        document.getElementById('hollowish').textContent = css;
        const ta = document.getElementById('rk-css');
        if (ta) ta.value = css;
        console.log('[hollowish] css güncellendi');
      }
      v = n;
    } catch {}
  }, 700);
})();
</script>"""


def version():
    return {"css": CSS.stat().st_mtime_ns, "page": PAGE.stat().st_mtime_ns}


def page():
    css = CSS.read_text()
    out = PAGE.read_text()
    out = re.sub(r'(<style id="hollowish">).*?(</style>)', lambda m: m[1] + css + m[2], out, count=1, flags=re.S)
    out = re.sub(r'(<textarea class="rk-css"[^>]*>).*?(</textarea>)', lambda m: m[1] + html.escape(css) + m[2], out, count=1, flags=re.S)
    return out + CLIENT


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(PREVIEW), **kw)

    def send(self, body, ctype):
        data = body.encode()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            return self.send(page(), "text/html; charset=utf-8")
        if path == "/hollowish.css":
            return self.send(CSS.read_text(), "text/css; charset=utf-8")
        if path == "/__version":
            return self.send(json.dumps(version()), "application/json")
        if path == "/favicon.ico":
            self.send_response(204)
            return self.end_headers()
        return super().do_GET()

    def log_message(self, fmt, *args):
        # on errors args[0] is an HTTPStatus, not the request line
        if "/__version" not in str(args[0] if args else ""):
            super().log_message(fmt, *args)


print(f"Hollowish önizleme: http://localhost:{PORT}")
http.server.ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
