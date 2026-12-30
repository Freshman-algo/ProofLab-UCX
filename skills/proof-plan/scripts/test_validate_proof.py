import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

from validate_proof import validate

SCRIPT = pathlib.Path(__file__).with_name("validate_proof.py")


def sample():
    return {"objective": "fixture", "environment": "mock", "version": "v1", "builder": "agent-a",
            "criteria": [{"id": "C1", "expected": "one", "actual": "one", "status": "pass",
                          "evidence": "mock.log"}],
            "review_required": True,
            "review": {"reviewer": "agent-b", "status": "accept", "evidence": "review.md"},
            "irreversible": False}


class TestProof(unittest.TestCase):
    def blocked(self, change):
        record = sample()
        change(record)
        self.assertTrue(validate(record))

    def test_ready(self):
        self.assertEqual(validate(sample()), [])

    def test_required_fields(self):
        for key in ("objective", "environment", "version", "builder"):
            with self.subTest(key):
                self.blocked(lambda r: r.pop(key))
        for key in ("id", "expected", "actual", "evidence"):
            with self.subTest(key):
                self.blocked(lambda r: r["criteria"][0].pop(key))

    def test_criteria_shape(self):
        for value in ([], ["x"], None):
            with self.subTest(value=value):
                self.blocked(lambda r: r.update(criteria=value))

    def test_status(self):
        for value in ("fail", "not-run", "blocked", "passed", None):
            with self.subTest(value=value):
                self.blocked(lambda r: r["criteria"][0].update(status=value))

    def test_placeholders(self):
        for key, value in (("evidence", "none"), ("actual", " Not Measured ")):
            with self.subTest(key):
                self.blocked(lambda r: r["criteria"][0].update({key: value}))

    def test_duplicate_id(self):
        self.blocked(lambda r: r["criteria"].append(dict(r["criteria"][0], id="c1 ")))

    def test_flags(self):
        for key in ("review_required", "irreversible"):
            with self.subTest(key):
                self.blocked(lambda r: r.pop(key))

    def test_review(self):
        for change in ({"reviewer": " AGENT A "}, {"reviewer": "agent\u200b-a"},
                       {"status": "pending"}, {"status": "ACCEPT"}, {"evidence": "none"}):
            with self.subTest(change=change):
                self.blocked(lambda r: r["review"].update(change))

    def test_rejection_cannot_be_switched_off(self):
        def change(r):
            r["review_required"] = False
            r["review"]["status"] = "reject"
        self.blocked(change)

    def test_irreversible(self):
        approval = {"status": "approved", "scope": "mock", "evidence": "record 1"}
        record = sample()
        record.update(irreversible=True, approval=approval)
        self.assertEqual(validate(record), [])
        for bad in (None, {}, dict(approval, status="denied"), dict(approval, evidence="none")):
            with self.subTest(bad=bad):
                self.blocked(lambda r: r.update(irreversible=True, approval=bad))
        self.blocked(lambda r: r.update(irreversible=True, approval=approval, review_required=False))

    def test_malformed(self):
        self.assertTrue(validate([]))


class TestCli(unittest.TestCase):
    def run_bytes(self, data):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder, "r.json")
            path.write_bytes(data)
            done = subprocess.run([sys.executable, "-B", str(SCRIPT), str(path)],
                                  capture_output=True, text=True)
        return done.returncode, json.loads(done.stdout)

    def test_exit_codes_and_encodings(self):
        text = json.dumps(sample())
        for encoding in ("utf-8", "utf-8-sig", "utf-16"):
            with self.subTest(encoding):
                self.assertEqual(self.run_bytes(text.encode(encoding))[0], 0)
        self.assertEqual(self.run_bytes(b"{}")[0], 1)

    def test_hostile_input(self):
        dup = json.dumps(sample()).replace('"status": "pass"', '"status": "fail", "status": "pass"')
        for data in (dup.encode(), b"[" * 200000, b"\x80"):
            with self.subTest(data[:10]):
                self.assertEqual(self.run_bytes(data)[0], 1)

    def test_skipped_review_is_visible(self):
        record = sample()
        record["review_required"] = False
        del record["review"]
        code, output = self.run_bytes(json.dumps(record).encode())
        self.assertEqual((code, output["review_skipped"]), (0, True))


if __name__ == "__main__":
    unittest.main()
