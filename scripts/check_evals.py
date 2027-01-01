#!/usr/bin/env python3
# Copyright (c) 2026-2027 Uchenna Lesedi Manyaka (Uche Labs).
"""Validate the eval catalog structure. Does not run model evals."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "evals" / "evals.json"


def main():
    errors = []
    try:
        data = json.loads(PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "blocked", "errors": [str(exc)]}, indent=2))
        return 1
    if data.get("status") != "not-run":
        errors.append("evals catalog status must remain 'not-run' until a host run is recorded")
    evals = data.get("evals")
    if not isinstance(evals, list) or not evals:
        errors.append("evals must be a non-empty list")
        evals = []
    ids = set()
    for index, item in enumerate(evals):
        if not isinstance(item, dict):
            errors.append(f"eval {index}: not an object")
            continue
        for key in ("id", "name", "prompt", "expected_output"):
            if key not in item or item.get(key) in ("", None):
                errors.append(f"eval {index}: missing {key}")
        ident = item.get("id")
        if ident in ids:
            errors.append(f"duplicate eval id {ident}")
        ids.add(ident)
        for relative in item.get("files") or []:
            if not (ROOT / relative).is_file():
                errors.append(f"eval {item.get('name')}: missing file {relative}")
    report = {
        "status": "blocked" if errors else "eval_catalog_ready",
        "errors": errors,
        "count": len(evals),
        "limitation": "Catalog checks do not execute model evals or prove host behavior.",
    }
    print(json.dumps(report, indent=2))
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
