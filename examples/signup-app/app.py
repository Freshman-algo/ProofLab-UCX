# Copyright (c) 2026-2027 Uchenna Lesedi Manyaka (Uche Labs).
"""Tiny in-memory signup service for ProofLab production-readiness practice."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import secrets
from urllib.parse import urlparse

USERS = {}
SESSIONS = {}
SIGNUP_ATTEMPTS = {}
RATE_LIMIT = 5


def reset_state():
    USERS.clear()
    SESSIONS.clear()
    SIGNUP_ATTEMPTS.clear()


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

    def _read_json(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/health":
            self._send(200, {"status": "ok", "users": len(USERS)})
            return
        if path == "/me":
            token = self.headers.get("Authorization", "").removeprefix("Bearer ").strip()
            email = SESSIONS.get(token)
            if not email:
                self._send(401, {"error": "auth required"})
                return
            self._send(200, {"email": email})
            return
        self._send(404, {"error": "not found"})

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            payload = self._read_json()
        except (UnicodeError, json.JSONDecodeError, ValueError):
            self._send(400, {"error": "invalid json"})
            return
        if path == "/signup":
            self._signup(payload)
            return
        if path == "/login":
            self._login(payload)
            return
        self._send(404, {"error": "not found"})

    def _signup(self, payload):
        client = self.client_address[0]
        SIGNUP_ATTEMPTS[client] = SIGNUP_ATTEMPTS.get(client, 0) + 1
        if SIGNUP_ATTEMPTS[client] > RATE_LIMIT:
            self._send(429, {"error": "rate limited"})
            return
        email = str(payload.get("email", "")).strip().casefold()
        password = str(payload.get("password", ""))
        if not email or "@" not in email:
            self._send(400, {"error": "email required"})
            return
        if len(password) < 8:
            self._send(400, {"error": "password too short"})
            return
        if email in USERS:
            self._send(409, {"error": "duplicate email"})
            return
        USERS[email] = {"email": email, "password": password}
        self._send(201, {"email": email, "users": len(USERS)})

    def _login(self, payload):
        email = str(payload.get("email", "")).strip().casefold()
        password = str(payload.get("password", ""))
        user = USERS.get(email)
        if not user or user["password"] != password:
            self._send(401, {"error": "invalid credentials"})
            return
        token = secrets.token_hex(16)
        SESSIONS[token] = email
        self._send(200, {"token": token})


def make_server(host="127.0.0.1", port=0):
    return ThreadingHTTPServer((host, port), Handler)


if __name__ == "__main__":
    server = make_server(port=8765)
    print("signup-app listening on http://127.0.0.1:8765")
    server.serve_forever()
