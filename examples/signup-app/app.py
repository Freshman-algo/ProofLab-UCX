"""Tiny in-memory signup service for ProofLab production-readiness practice."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from urllib.parse import urlparse

USERS = {}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def _send(self, code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/health":
            self._send(200, {"status": "ok", "users": len(USERS)})
            return
        self._send(404, {"error": "not found"})

    def do_POST(self):
        path = urlparse(self.path).path
        if path != "/signup":
            self._send(404, {"error": "not found"})
            return
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeError, json.JSONDecodeError):
            self._send(400, {"error": "invalid json"})
            return
        email = str(payload.get("email", "")).strip().casefold()
        if not email or "@" not in email:
            self._send(400, {"error": "email required"})
            return
        if email in USERS:
            self._send(409, {"error": "duplicate email"})
            return
        USERS[email] = {"email": email}
        self._send(201, {"email": email, "users": len(USERS)})


def make_server(host="127.0.0.1", port=0):
    return ThreadingHTTPServer((host, port), Handler)


if __name__ == "__main__":
    server = make_server(port=8765)
    print("signup-app listening on http://127.0.0.1:8765")
    server.serve_forever()
