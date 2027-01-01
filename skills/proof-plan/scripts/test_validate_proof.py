# Copyright (c) 2026-2027 Uchenna Lesedi Manyaka (Uche Labs).
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from validate_proof import validate

SCRIPT = Path(__file__).with_name("validate_proof.py")
ROOT = Path(__file__).resolve().parents[3]


def sample():
    return {
        "objective": "fixture",
        "environment": "mock",
        "version": "v1",
        "builder": "builder-a",
        "criteria": [
            {
                "id": "C1",
                "expected": "one",
                "actual": "one",
                "status": "pass",
                "evidence": "mock.log",
            }
        ],
        "review_required": True,
        "review": {"reviewer": "reviewer-b", "status": "accept", "evidence": "review.md"},
        "irreversible": False,
    }


def run_cli(path):
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(path)],
        capture_output=True,
        text=True,
        check=False,
    )


class TestProof(unittest.TestCase):
    def test_ready(self):
        self.assertEqual(validate(sample()), [])

    def test_failed(self):
        record = sample()
        record["criteria"][0]["status"] = "fail"
        self.assertTrue(validate(record))

    def test_not_run(self):
        record = sample()
        record["criteria"][0]["status"] = "not-run"
        self.assertTrue(validate(record))

    def test_missing_evidence(self):
        record = sample()
        del record["criteria"][0]["evidence"]
        self.assertTrue(validate(record))

    def test_duplicate(self):
        record = sample()
        record["criteria"].append(record["criteria"][0].copy())
        self.assertTrue(validate(record))

    def test_self_review(self):
        record = sample()
        record["review"]["reviewer"] = " Builder-A "
        self.assertTrue(validate(record))

    def test_irreversible_missing_approval(self):
        record = sample()
        record["irreversible"] = True
        self.assertTrue(validate(record))

    def test_irreversible_record(self):
        record = sample()
        record["irreversible"] = True
        record["approval"] = {
            "status": "approved",
            "scope": "mock",
            "evidence": "approval record",
        }
        self.assertEqual(validate(record), [])

    def test_missing_flag(self):
        record = sample()
        del record["irreversible"]
        self.assertTrue(validate(record))

    def test_malformed(self):
        self.assertTrue(validate([]))

    def test_contradictory_pass(self):
        record = sample()
        record["criteria"][0]["actual"] = "zero"
        errors = validate(record)
        self.assertTrue(any("actual does not match expected" in error for error in errors))

    def test_placeholder_evidence(self):
        record = sample()
        record["criteria"][0]["evidence"] = "none"
        errors = validate(record)
        self.assertTrue(any("placeholder evidence" in error for error in errors))

    def test_placeholder_actual(self):
        record = sample()
        record["criteria"][0]["actual"] = "not measured"
        errors = validate(record)
        self.assertTrue(any("placeholder actual" in error for error in errors))

    def test_zero_width_self_review(self):
        record = sample()
        record["review"]["reviewer"] = "builder-a\u200b"
        self.assertTrue(validate(record))

    def test_duplicate_criterion_id_normalized(self):
        record = sample()
        record["criteria"].append(
            {
                "id": " c1 ",
                "expected": "one",
                "actual": "one",
                "status": "pass",
                "evidence": "mock.log",
            }
        )
        errors = validate(record)
        self.assertTrue(any("duplicate criterion" in error for error in errors))

    def test_irreversible_requires_review(self):
        record = sample()
        record["irreversible"] = True
        record["review_required"] = False
        del record["review"]
        record["approval"] = {
            "status": "approved",
            "scope": "mock deploy",
            "evidence": "approval record",
        }
        errors = validate(record)
        self.assertTrue(any("irreversible work requires review" in error for error in errors))

    def test_approval_requires_status(self):
        record = sample()
        record["irreversible"] = True
        record["approval"] = {"scope": "mock", "evidence": "approval record"}
        errors = validate(record)
        self.assertTrue(any("status 'approved'" in error for error in errors))

    def test_review_can_be_skipped_when_reversible(self):
        record = sample()
        record["review_required"] = False
        del record["review"]
        self.assertEqual(validate(record), [])

    def production_sample(self):
        record = sample()
        record["production_required"] = True
        record["scope"] = {
            "accounts": False,
            "public_endpoint": False,
            "persistent_data": False,
            "payments": False,
        }
        record["production"] = {
            gate: {"status": "pass", "check": f"{gate} checked", "evidence": f"{gate}.log"}
            for gate in (
                "tests",
                "secrets",
                "error_handling",
                "logging",
                "deploy",
                "rollback",
            )
        }
        return record

    def test_production_ready(self):
        self.assertEqual(validate(self.production_sample()), [])

    def test_production_missing_gate(self):
        record = self.production_sample()
        del record["production"]["secrets"]
        errors = validate(record)
        self.assertTrue(any("production gate secrets: missing" in error for error in errors))

    def test_production_requires_review(self):
        record = self.production_sample()
        record["review_required"] = False
        errors = validate(record)
        self.assertTrue(any("production readiness requires review" in error for error in errors))

    def test_production_placeholder_evidence(self):
        record = self.production_sample()
        record["production"]["rollback"]["evidence"] = "tbd"
        errors = validate(record)
        self.assertTrue(any("production gate rollback" in error for error in errors))

    def test_production_requires_scope(self):
        record = self.production_sample()
        del record["scope"]
        errors = validate(record)
        self.assertTrue(any("scope.accounts" in error for error in errors))

    def test_accounts_require_auth_gate(self):
        record = self.production_sample()
        record["scope"]["accounts"] = True
        errors = validate(record)
        self.assertTrue(any("production gate auth: missing" in error for error in errors))
        record["production"]["auth"] = {
            "status": "pass",
            "check": "unsigned request rejected",
            "evidence": "auth.log",
        }
        self.assertEqual(validate(record), [])

    def test_payments_require_payments_safety_gate(self):
        record = self.production_sample()
        record["scope"]["payments"] = True
        errors = validate(record)
        self.assertTrue(any("production gate payments_safety: missing" in error for error in errors))


class TestCli(unittest.TestCase):
    def write_json(self, payload):
        handle = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8")
        with handle:
            if isinstance(payload, str):
                handle.write(payload)
            else:
                json.dump(payload, handle)
        self.addCleanup(lambda: Path(handle.name).unlink(missing_ok=True))
        return handle.name

    def test_structure_ready_example(self):
        result = run_cli(ROOT / "examples" / "structure-ready.json")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["status"], "structure_ready_for_review")
        self.assertEqual(result.stderr, "")

    def test_text_report(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(ROOT / "examples" / "blocked.json"), "--format", "text"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("Verdict: Not ready for review", result.stdout)
        self.assertIn("Blocked because:", result.stdout)
        self.assertEqual(result.stderr, "")

    def test_blocked_example(self):
        result = run_cli(ROOT / "examples" / "blocked.json")
        self.assertEqual(result.returncode, 1)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["status"], "blocked")
        self.assertTrue(payload["errors"])

    def test_production_ready_example(self):
        result = run_cli(ROOT / "examples" / "production-ready.json")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["status"], "structure_ready_for_review")

    def test_production_blocked_example(self):
        result = run_cli(ROOT / "examples" / "production-blocked.json")
        self.assertEqual(result.returncode, 1)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["status"], "blocked")
        self.assertTrue(any("production gate" in error for error in payload["errors"]))

    def test_duplicate_json_keys(self):
        path = self.write_json(
            """{
              "objective":"fixture","environment":"mock","version":"v1","builder":"builder-a",
              "criteria":[{"id":"C1","expected":"one","actual":"one","status":"fail","status":"pass","evidence":"mock.log"}],
              "review_required":true,
              "review":{"reviewer":"reviewer-b","status":"reject","status":"accept","evidence":"review.md"},
              "irreversible":false
            }"""
        )
        result = run_cli(path)
        self.assertEqual(result.returncode, 1)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["status"], "blocked")
        self.assertTrue(any("duplicate JSON key" in error for error in payload["errors"]))
        self.assertEqual(result.stderr, "")

    def test_missing_argument(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 1)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["status"], "blocked")
        self.assertEqual(result.stderr, "")

    def test_invalid_json(self):
        path = self.write_json("not json")
        result = run_cli(path)
        self.assertEqual(result.returncode, 1)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["status"], "blocked")
        self.assertEqual(result.stderr, "")

    def test_missing_file(self):
        result = run_cli("/no/such/prooflab-evidence.json")
        self.assertEqual(result.returncode, 1)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["status"], "blocked")
        self.assertEqual(result.stderr, "")

    def test_uppercase_status_message(self):
        record = sample()
        record["criteria"][0]["status"] = "PASS"
        errors = validate(record)
        self.assertTrue(any("case-sensitive" in error and "PASS" in error for error in errors))

    def test_symlink_rejected(self):
        source = self.write_json(sample())
        link = source + ".link"
        try:
            Path(link).symlink_to(source)
        except (OSError, NotImplementedError) as exc:
            self.skipTest(
                "symlink creation is unavailable on this host "
                f"({exc}). The checker still refuses symlink evidence paths "
                "on Linux and macOS, where this test can create a link."
            )
        self.addCleanup(lambda: Path(link).unlink(missing_ok=True))
        result = run_cli(link)
        self.assertEqual(result.returncode, 1)
        payload = json.loads(result.stdout)
        self.assertTrue(any("symlink" in error for error in payload["errors"]))
        self.assertEqual(result.stderr, "")

    def test_symlink_creation_failure_is_skipped(self):
        source = self.write_json(sample())
        link = source + ".link"

        def refuse(_self, _target):
            raise OSError(1314, "A required privilege is not held by the client")

        original = Path.symlink_to
        Path.symlink_to = refuse
        try:
            with self.assertRaises(unittest.SkipTest) as raised:
                self.test_symlink_rejected()
        finally:
            Path.symlink_to = original
        self.assertIn("symlink creation is unavailable", str(raised.exception))
        self.assertFalse(Path(link).exists())

    def test_latin1_encoding_message(self):
        handle = tempfile.NamedTemporaryFile("wb", suffix=".json", delete=False)
        with handle:
            handle.write(b'{"objective":"caf\xe9"}')
        self.addCleanup(lambda: Path(handle.name).unlink(missing_ok=True))
        result = run_cli(handle.name)
        self.assertEqual(result.returncode, 1)
        payload = json.loads(result.stdout)
        self.assertTrue(any("UTF-8 or UTF-16" in error for error in payload["errors"]))
        self.assertEqual(result.stderr, "")

    def test_deeply_nested_json(self):
        depth = sys.getrecursionlimit() + 50
        path = self.write_json('{"a":' * depth + "null" + "}" * depth)
        result = run_cli(path)
        self.assertEqual(result.returncode, 1)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["status"], "blocked")
        self.assertTrue(payload["errors"])
        self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main()
