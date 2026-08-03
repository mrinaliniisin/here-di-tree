#!/usr/bin/env python3
"""Serve Here-Di-Tree with caching disabled, so the browser always loads the
latest index.html. Run:  python3 serve.py   then open http://localhost:8000

Plain `python3 -m http.server` does NOT set no-cache headers, which is why
Safari kept showing stale, "mangled" versions after edits.
"""
import http.server, socketserver, sys, os, re, urllib.parse

# Port: first CLI arg, else $PORT, else 8000. Serves the current directory.
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else int(os.environ.get("PORT", "8000"))
# If GEDCOM_OUT is set, the app can POST its tree to /save.ged and we write it there.
# (Browsers — especially Safari — can't write files directly, so the server does it.)
GEDCOM_OUT = os.environ.get("GEDCOM_OUT", "").strip()
# Nightly/on-demand backups: the app POSTs a self-contained GEDCOM (photos embedded
# inline, app state in a custom _HDOPTS tag) to /backup?name=<file>.ged.
# Default location sits next to GEDCOM_OUT if set, else a folder in the served directory.
BACKUP_DIR = os.environ.get("BACKUP_DIR", "").strip() or (
    os.path.join(os.path.dirname(os.path.abspath(GEDCOM_OUT)), "heredit-backups")
    if GEDCOM_OUT else os.path.abspath("heredit-backups"))

def safe_backup_name(raw):
    name = os.path.basename(urllib.parse.unquote(raw or ""))     # strip any path components
    name = re.sub(r"[^A-Za-z0-9._\- ]+", "", name).strip() or "backup"
    if not re.search(r"\.(ged|json)$", name, re.I):              # keep .ged / .json; default to .ged
        name += ".ged"
    return name

class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def do_GET(self):
        if self.path.split("?")[0].rstrip("/") == "/backup-dir":
            self.send_response(200); self.send_header("Content-Type", "text/plain"); self.end_headers()
            self.wfile.write(BACKUP_DIR.encode()); return
        return super().do_GET()

    def do_POST(self):
        route = self.path.split("?")[0].rstrip("/")
        if route == "/save.ged" and GEDCOM_OUT:
            try:
                n = int(self.headers.get("Content-Length", 0) or 0)
                data = self.rfile.read(n)
                tmp = GEDCOM_OUT + ".tmp"
                with open(tmp, "wb") as f:
                    f.write(data)
                os.replace(tmp, GEDCOM_OUT)          # atomic replace
                self.send_response(200); self.end_headers(); self.wfile.write(b"ok")
            except Exception as e:
                self.send_response(500); self.end_headers(); self.wfile.write(str(e).encode())
        elif route == "/backup":
            try:
                q = urllib.parse.urlparse(self.path).query
                raw = urllib.parse.parse_qs(q).get("name", ["backup.json"])[0]
                name = safe_backup_name(raw)
                os.makedirs(BACKUP_DIR, exist_ok=True)
                dest = os.path.join(BACKUP_DIR, name)
                n = int(self.headers.get("Content-Length", 0) or 0)
                data = self.rfile.read(n)
                tmp = dest + ".tmp"
                with open(tmp, "wb") as f:
                    f.write(data)
                os.replace(tmp, dest)
                self.send_response(200); self.end_headers(); self.wfile.write(("saved " + name).encode())
            except Exception as e:
                self.send_response(500); self.end_headers(); self.wfile.write(str(e).encode())
        else:
            self.send_response(404); self.end_headers()

if __name__ == "__main__":
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        extra = f"  —  auto-saving GEDCOM to {GEDCOM_OUT}" if GEDCOM_OUT else ""
        print(f"Here-Di-Tree served (no cache) at http://localhost:{PORT}{extra}  —  backups → {BACKUP_DIR}  —  Ctrl+C to stop")
        httpd.serve_forever()
