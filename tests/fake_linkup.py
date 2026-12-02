"""A local stand-in for the Linkup route on api.specstream.ai, so the tests run offline and spend nothing.

It answers Linkup's reply shapes, with a result whose content is empty and a source with an empty name."""
from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

RESULTS = {"results": [
    {"type": "text", "name": "Series B rounds in Europe, November 2026", "url": "https://news.example/eu-series-b",
     "content": "Twelve startups closed a Series B.", "favicon": ""},
    {"type": "text", "name": "", "url": "https://fund.example/portfolio", "content": "", "favicon": ""},
], "specstream": {"request_id": "req_test", "price_usd": 0.001}}
ANSWER = {"answer": "Twelve startups", "sources": [
    {"name": "Series B rounds in Europe", "url": "https://news.example/eu-series-b", "snippet": "Twelve startups", "favicon": ""},
    {"name": "", "url": "https://fund.example/portfolio", "snippet": "", "favicon": ""},
], "specstream": {"request_id": "req_test2", "price_usd": 0.005}}


class Handler(BaseHTTPRequestHandler):
    seen: list[dict] = []

    def log_message(self, *args):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        auth = self.headers.get("Authorization") or ""
        Handler.seen.append({"path": self.path, "body": body, "auth": auth})
        if self.path != "/search":
            return self.send(404, {"detail": "Not Found"})
        if auth.strip() in ("", "Bearer", "Bearer None"):
            return self.send(401, {"statusCode": 401, "error": {"code": "MISSING_API_KEY", "message": "Missing API key.", "details": []}})
        if not body.get("q"):
            return self.send(400, {"statusCode": 400, "error": {"code": "UNSUPPORTED_QUERY", "message": "Send q, the question to search for.", "details": []}})
        return self.send(200, ANSWER if body.get("outputType") == "sourcedAnswer" else RESULTS)

    def send(self, status, body):
        raw = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


def start() -> tuple[ThreadingHTTPServer, str]:
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"
