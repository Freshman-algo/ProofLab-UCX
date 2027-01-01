# Copyright (c) 2026-2027 Uchenna Lesedi Manyaka (Uche Labs).
import json
import tempfile
import unittest
from pathlib import Path

from validate_knowledge import validate_file

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "knowledge" / "prooflab.jsonl"


class KnowledgeTests(unittest.TestCase):
    def test_committed_records_pass(self):
        records, errors = validate_file(DATA)
        self.assertEqual(errors, [])
        self.assertGreaterEqual(len(records), 1)

    def write_line(self, record):
        handle = tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False, encoding="utf-8")
        with handle:
            handle.write(json.dumps(record) + "\n")
        self.addCleanup(lambda: Path(handle.name).unlink(missing_ok=True))
        return Path(handle.name)

    def sample(self):
        return {
            "id": "sample",
            "instruction": "What license is this?",
            "response": "The LICENSE file is MIT.",
            "source_path": "LICENSE",
            "source_commit": "d100168",
            "kind": "license",
        }

    def test_email_is_blocked(self):
        record = self.sample()
        record["response"] = "Contact owner@example.com"
        _, errors = validate_file(self.write_line(record))
        self.assertTrue(any("email" in error for error in errors))

    def test_secret_is_blocked(self):
        record = self.sample()
        record["response"] = "api_key=abcd1234"
        _, errors = validate_file(self.write_line(record))
        self.assertTrue(any("secret" in error for error in errors))

    def test_account_number_is_blocked(self):
        record = self.sample()
        record["response"] = "Account 123456789 is not allowed"
        _, errors = validate_file(self.write_line(record))
        self.assertTrue(any("account-number" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
