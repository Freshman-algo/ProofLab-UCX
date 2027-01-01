# Copyright (c) 2026-2027 Uchenna Lesedi Manyaka (Uche Labs).
"""Tiny persistent store with snapshot and restore. Fixture only."""
import json
from pathlib import Path


class Store:
    def __init__(self, path):
        self.path = Path(path)
        self.data = {}
        if self.path.is_file():
            self.data = json.loads(self.path.read_text(encoding="utf-8"))

    def put(self, key, value):
        self.data[key] = value
        self._write()

    def snapshot(self, backup_path):
        Path(backup_path).write_text(json.dumps(self.data, sort_keys=True), encoding="utf-8")

    def restore(self, backup_path):
        self.data = json.loads(Path(backup_path).read_text(encoding="utf-8"))
        self._write()

    def _write(self):
        self.path.write_text(json.dumps(self.data, sort_keys=True), encoding="utf-8")
