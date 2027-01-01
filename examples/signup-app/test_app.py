import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from app import USERS, make_server


class SignupAppTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        USERS.clear()
        cls.server = make_server()
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        host, port = cls.server.server_address
        cls.base = f"http://{host}:{port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def post(self, payload):
        request = Request(
            self.base + "/signup",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request) as response:
                return response.status, json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            return exc.code, json.loads(exc.read().decode("utf-8"))

    def test_health(self):
        with urlopen(self.base + "/health") as response:
            payload = json.loads(response.read().decode("utf-8"))
        self.assertEqual(response.status, 200)
        self.assertEqual(payload["status"], "ok")

    def test_signup_creates_one_user(self):
        USERS.clear()
        status, payload = self.post({"email": "Ada@Example.com"})
        self.assertEqual(status, 201)
        self.assertEqual(payload["users"], 1)
        self.assertEqual(list(USERS), ["ada@example.com"])

    def test_duplicate_email_rejected(self):
        USERS.clear()
        self.post({"email": "ada@example.com"})
        status, payload = self.post({"email": "ADA@example.com"})
        self.assertEqual(status, 409)
        self.assertEqual(payload["error"], "duplicate email")
        self.assertEqual(len(USERS), 1)

    def test_missing_email_rejected(self):
        status, payload = self.post({})
        self.assertEqual(status, 400)
        self.assertEqual(payload["error"], "email required")


if __name__ == "__main__":
    unittest.main()
