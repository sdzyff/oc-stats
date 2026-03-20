"""
HTTP server for oc-stats Web Dashboard.
Serves REST API + built Next.js static files.
"""

import json
import os
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

from oc_stats.analyzer import compute_stats
from oc_stats.db import list_projects, get_db_path

STATIC_DIR = Path(__file__).parent / "static"


class OcStatsHandler(BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        # Suppress default access log
        pass

    def _send_json(self, data: dict, status: int = 200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path: Path):
        ext = path.suffix.lower()
        content_types = {
            ".html": "text/html; charset=utf-8",
            ".js": "application/javascript",
            ".css": "text/css",
            ".json": "application/json",
            ".png": "image/png",
            ".ico": "image/x-icon",
            ".svg": "image/svg+xml",
            ".woff2": "font/woff2",
            ".woff": "font/woff",
        }
        content_type = content_types.get(ext, "application/octet-stream")
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        def qs_get(key, default=None):
            vals = qs.get(key, [])
            return vals[0] if vals else default

        # ── REST API ──────────────────────────────────────────────────────
        if path == "/api/stats":
            try:
                stats = compute_stats(
                    project=qs_get("project"),
                    since=qs_get("since", "7d"),
                    agent_filter=qs_get("agent"),
                    provider_filter=qs_get("provider"),
                    model_filter=qs_get("model"),
                )
                self._send_json(stats)
            except Exception as e:
                self._send_json({"error": str(e)}, 500)
            return

        if path == "/api/projects":
            try:
                projects = list_projects()
                self._send_json({"projects": projects})
            except Exception as e:
                self._send_json({"error": str(e)}, 500)
            return

        # ── Static files ──────────────────────────────────────────────────
        if path == "/" or path == "":
            path = "/index.html"

        # Prevent path traversal
        try:
            target = (STATIC_DIR / path.lstrip("/")).resolve()
            if not str(target).startswith(str(STATIC_DIR.resolve())):
                self.send_response(403)
                self.end_headers()
                return
        except Exception:
            self.send_response(400)
            self.end_headers()
            return

        if target.exists() and target.is_file():
            self._send_file(target)
            return

        # SPA fallback — serve index.html for client-side routing
        index = STATIC_DIR / "index.html"
        if index.exists():
            self._send_file(index)
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Not found. Run `oc-stats-build` to build the frontend.")


def _find_free_port(start: int = 7823) -> int:
    import socket
    for port in range(start, start + 100):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    return start


def main():
    db = get_db_path()
    if not db.exists():
        print(f"Error: OpenCode database not found at {db}", file=sys.stderr)
        sys.exit(1)

    port = _find_free_port()
    url = f"http://127.0.0.1:{port}/"

    server = HTTPServer(("127.0.0.1", port), OcStatsHandler)
    print(f"OC Stats Dashboard: {url}")
    print("Press Ctrl+C to stop.")

    threading.Timer(0.8, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    main()
