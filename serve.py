"""Local server with a shared repository tally. Run with python serve.py."""
import json
import sqlite3
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB = ROOT / "orders.sqlite3"
REPOS = {p['name'] for p in json.loads((ROOT / 'data.json').read_text('utf8'))['projects']}


class Handler(BaseHTTPRequestHandler):
    def tally(self, name=None):
        with closing(sqlite3.connect(DB)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS repo_orders (name TEXT PRIMARY KEY, total INTEGER)")
            if name:
                db.execute("INSERT INTO repo_orders VALUES (?, 1) ON CONFLICT(name) DO UPDATE SET total=total+1", (name,))
            counts = dict(db.execute("SELECT name, total FROM repo_orders"))
        self.reply("application/json", json.dumps(counts).encode())

    def reply(self, mime, body):
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/orders":
            self.tally()
        elif self.path in ("/", "/index.html"):
            self.reply("text/html; charset=utf-8", (ROOT / "index.html").read_bytes())
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/api/orders":
            return self.send_error(404)
        if self.headers.get_content_type() != "application/json":
            return self.send_error(415)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 128:
                raise ValueError
            name = json.loads(self.rfile.read(size))["name"]
            if not isinstance(name, str) or name not in REPOS:
                raise ValueError
        except (ValueError, KeyError, TypeError):
            return self.send_error(400)
        self.tally(name)


if __name__ == "__main__":
    print("http://127.0.0.1:8080")
    ThreadingHTTPServer(("127.0.0.1", 8080), Handler).serve_forever()
