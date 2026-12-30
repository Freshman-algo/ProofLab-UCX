"""Regression tests for optional review integrity and release fixtures."""
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

from test_validate_proof import sample
from validate_proof import validate

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]


class ReviewIntegrity(unittest.TestCase):
    def test_optional_review_must_be_valid_if_present(self):
        for review in (None, "reject", {}, {"status": "accept"},
                       {"reviewer": "agent-a", "status": "accept", "evidence": "review.md"},
                       {"reviewer": "agent-b", "status": "reject", "evidence": "review.md"}):
            with self.subTest(review=review):
                record = sample()
                record.update(review_required=False, review=review)
                self.assertTrue(validate(record))

    def test_optional_distinct_accepted_review_is_allowed(self):
        record = sample()
        record["review_required"] = False
        self.assertEqual(validate(record), [])

    def test_unknown_identity_is_not_evidence(self):
        for key, val in (("builder", "unknown"), ("builder", "unknown builder")):
            with self.subTest(key=key, val=val):
                record = sample()
                record[key] = val
                self.assertTrue(validate(record))
        for value in ("unknown", "unknown reviewer", "n/a", "---"):
            with self.subTest(value=value):
                record = sample()
                record["review"]["reviewer"] = value
                self.assertTrue(validate(record))

    def test_legacy_approval_requires_explicit_migration(self):
        record = sample()
        record.update(irreversible=True, approval={"scope": "mock", "evidence": "approval record"})
        errors = validate(record)
        self.assertTrue(errors)
        self.assertTrue(any("legacy" in error for error in errors))
        record["approval"]["status"] = "approved"
        self.assertEqual(validate(record), [])

    def test_review_skipped_flag_respects_supplied_review(self):
        record = sample()
        record["review_required"] = False
        with tempfile.TemporaryDirectory() as folder:
            file = pathlib.Path(folder) / "record.json"
            file.write_text(json.dumps(record))
            result = subprocess.run([sys.executable, "-B", str(HERE / "validate_proof.py"),
                                     str(file)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0)
            self.assertIs(json.loads(result.stdout)["review_skipped"], False)

    def test_public_examples_exact_exit_and_json(self):
        for filename, status, code in (("structure-ready.json", "structure_ready_for_review", 0),
                                       ("blocked.json", "blocked", 1)):
            with self.subTest(filename=filename):
                result = subprocess.run([sys.executable, "-B", str(HERE / "validate_proof.py"),
                                         str(ROOT / "examples" / filename)], capture_output=True, text=True)
                self.assertEqual(result.returncode, code, result.stderr)
                self.assertEqual(json.loads(result.stdout)["status"], status)


if __name__ == "__main__":
    unittest.main()
