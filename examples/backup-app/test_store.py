# Copyright (c) 2026-2027 Uchenna Lesedi Manyaka (Uche Labs).
import tempfile
import unittest
from pathlib import Path

from store import Store


class BackupRestoreTest(unittest.TestCase):
    def test_restore_recovers_snapshot(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            store = Store(root / "data.json")
            store.put("user", "ada")
            store.snapshot(root / "backup.json")
            store.put("user", "grace")
            store.restore(root / "backup.json")
            reloaded = Store(root / "data.json")
            self.assertEqual(reloaded.data, {"user": "ada"})

    def test_missing_backup_fails(self):
        with tempfile.TemporaryDirectory() as folder:
            store = Store(Path(folder) / "data.json")
            with self.assertRaises(FileNotFoundError):
                store.restore(Path(folder) / "missing.json")


if __name__ == "__main__":
    unittest.main()
