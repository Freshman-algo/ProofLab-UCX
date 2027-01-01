#!/usr/bin/env python3
# Copyright (c) 2026-2027 Uchenna Lesedi Manyaka (Uche Labs).
"""Validate knowledge JSONL records. Blocks secrets, emails, and account numbers."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT / "data" / "knowledge" / "prooflab.jsonl"
SCHEMA = ROOT / "schemas" / "knowledge-record.schema.json"
REQUIRED = ("id", "instruction", "response", "source_path", "source_commit", "kind")
KINDS = {"howto", "rule", "limit", "history", "license"}
COMMIT = re.compile(r"^[0-9a-f]{7,40}$")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
SECRET = re.compile(
    r"(?i)("
    r"(api[_-]?key|secret|password|token)\s*[:=]\s*\S+"
    r"|BEGIN (RSA |OPENSSH |EC )?PRIVATE KEY"
    r"|ghp_[A-Za-z0-9]{20,}"
    r"|sk-[A-Za-z0-9]{20,}"
    r"|AKIA[0-9A-Z]{16}"
    r")"
)
ACCOUNT = re.compile(r"\b\d{8,17}\b")


def load_records(path):
    records = []
    errors = []
    text = Path(path).read_text(encoding="utf-8")
    for index, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            errors.append(f"line {index}: not valid JSON ({exc})")
            continue
        records.append((index, record))
    return records, errors


def scan_text(label, value, errors):
    if EMAIL.search(value):
        errors.append(f"{label}: email address is not allowed")
    if SECRET.search(value):
        errors.append(f"{label}: secret-like value is not allowed")
    if ACCOUNT.search(value):
        errors.append(f"{label}: account-number-like digits are not allowed")


def validate_record(index, record, seen):
    errors = []
    label = f"line {index}"
    if not isinstance(record, dict):
        return [f"{label}: record must be an object"]
    extra = sorted(set(record) - set(REQUIRED))
    if extra:
        errors.append(f"{label}: unexpected fields: {', '.join(extra)}")
    for key in REQUIRED:
        value = record.get(key)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{label}: missing {key}")
        else:
            scan_text(f"{label} {key}", value, errors)
    ident = record.get("id")
    if isinstance(ident, str):
        if ident in seen:
            errors.append(f"{label}: duplicate id {ident}")
        seen.add(ident)
    kind = record.get("kind")
    if isinstance(kind, str) and kind not in KINDS:
        errors.append(f"{label}: kind must be one of {', '.join(sorted(KINDS))}")
    commit = record.get("source_commit")
    if isinstance(commit, str) and not COMMIT.fullmatch(commit):
        errors.append(f"{label}: source_commit must be a git commit hash")
    source = record.get("source_path")
    if isinstance(source, str) and source.strip():
        target = ROOT / source
        if not target.is_file():
            errors.append(f"{label}: source_path not found: {source}")
    return errors


def validate_file(path):
    errors = []
    if not SCHEMA.is_file():
        errors.append("missing schemas/knowledge-record.schema.json")
    records, load_errors = load_records(path)
    errors.extend(load_errors)
    seen = set()
    for index, record in records:
        errors.extend(validate_record(index, record, seen))
    if not records and not load_errors:
        errors.append("knowledge file has no records")
    return records, errors


def main(argv=None):
    args = list(argv or sys.argv[1:])
    path = Path(args[0]) if args else DEFAULT
    if not path.is_file():
        print(json.dumps({"status": "blocked", "errors": [f"missing {path}"]}, indent=2))
        return 1
    records, errors = validate_file(path)
    report = {
        "status": "blocked" if errors else "knowledge_ready",
        "count": len(records),
        "errors": errors,
        "limitation": "This check blocks secrets, emails and account numbers. It does not prove a model will follow the records.",
    }
    print(json.dumps(report, indent=2))
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
