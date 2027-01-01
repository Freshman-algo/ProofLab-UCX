# Copyright (c) 2026-2027 Uchenna Lesedi Manyaka (Uche Labs).
import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from app import RATE_LIMIT, make_server, reset_state


class SignupAppTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        reset_state()
        cls.server = make_server()
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        host, port = cls.server.server_address
        cls.base = f"http://{host}:{port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        reset_state()

    def request(self, method, path, payload=None, token=None):
        headers = {"Content-Type": "application/json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        data = None if payload is None else json.dumps(payload).encode("utf-8")
        request = Request(self.base + path, data=data, headers=headers, method=method)
        try:
            with urlopen(request) as response:
                return response.status, json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            return exc.code, json.loads(exc.read().decode("utf-8"))

    def test_health(self):
        status, payload = self.request("GET", "/health")
        self.assertEqual(status, 200)
        self.assertEqual(payload["status"], "ok")

    def test_signup_creates_one_user(self):
        status, payload = self.request(
            "POST", "/signup", {"email": "Ada@Example.com", "password": "password1"}
        )
        self.assertEqual(status, 201)
        self.assertEqual(payload["users"], 1)

    def test_duplicate_email_rejected(self):
        self.request("POST", "/signup", {"email": "ada@example.com", "password": "password1"})
        status, payload = self.request(
            "POST", "/signup", {"email": "ADA@example.com", "password": "password1"}
        )
        self.assertEqual(status, 409)
        self.assertEqual(payload["error"], "duplicate email")

    def test_missing_email_rejected(self):
        status, payload = self.request("POST", "/signup", {"password": "password1"})
        self.assertEqual(status, 400)
        self.assertEqual(payload["error"], "email required")

    def test_me_requires_auth(self):
        status, payload = self.request("GET", "/me")
        self.assertEqual(status, 401)
        self.assertEqual(payload["error"], "auth required")

    def test_login_then_me(self):
        self.request("POST", "/signup", {"email": "ada@example.com", "password": "password1"})
        status, payload = self.request(
            "POST", "/login", {"email": "ada@example.com", "password": "password1"}
        )
        self.assertEqual(status, 200)
        me_status, me_payload = self.request("GET", "/me", token=payload["token"])
        self.assertEqual(me_status, 200)
        self.assertEqual(me_payload["email"], "ada@example.com")

    def test_signup_rate_limit(self):
        last_status = None
        for index in range(RATE_LIMIT + 1):
            last_status, payload = self.request(
                "POST",
                "/signup",
                {"email": f"user{index}@example.com", "password": "password1"},
            )
        self.assertEqual(last_status, 429)
        self.assertEqual(payload["error"], "rate limited")


if __name__ == "__main__":
    unittest.main()
