#!/usr/bin/env python3
# Copyright (c) 2026-2027 Uchenna Lesedi Manyaka (Uche Labs).
"""Run ProofLab's local checks. Exit 0 only if every required check passes."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIPPED = re.compile(r"skipped=(\d+)")


def run(command):
    return subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)


def skipped_count(stdout, stderr):
    match = SKIPPED.search(f"{stdout}\n{stderr}")
    return int(match.group(1)) if match else 0


def expect_exit(command, expected):
    result = run(command)
    skipped = skipped_count(result.stdout, result.stderr)
    return {
        "command": command,
        "exit": result.returncode,
        "ok": result.returncode == expected,
        "skipped": skipped,
        "stdout": result.stdout[-2000:],
        "stderr": result.stderr[-1000:],
    }


def main():
    checks = [
        expect_exit(
            [sys.executable, "-m", "unittest", "discover", "-s", "skills/proof-plan/scripts", "-p", "test_*.py", "-v"],
            0,
        ),
        expect_exit(
            [sys.executable, "-m", "unittest", "discover", "-s", "scripts", "-p", "test_*.py"],
            0,
        ),
        expect_exit(
            [sys.executable, "scripts/claim_board.py", "examples/claim-board/board.json"],
            0,
        ),
        expect_exit(
            [sys.executable, "-m", "unittest", "discover", "-s", "examples/signup-app", "-p", "test_*.py"],
            0,
        ),
        expect_exit(
            [sys.executable, "-m", "unittest", "discover", "-s", "examples/checkout-app", "-p", "test_*.py"],
            0,
        ),
        expect_exit(
            [sys.executable, "-m", "unittest", "discover", "-s", "examples/backup-app", "-p", "test_*.py"],
            0,
        ),
        expect_exit([sys.executable, "scripts/verify_install.py"], 0),
        expect_exit([sys.executable, "scripts/check_evals.py"], 0),
        expect_exit([sys.executable, "scripts/validate_knowledge.py"], 0),
        expect_exit(
            [sys.executable, "skills/proof-plan/scripts/validate_proof.py", "examples/structure-ready.json"],
            0,
        ),
        expect_exit(
            [sys.executable, "skills/proof-plan/scripts/validate_proof.py", "examples/production-ready.json"],
            0,
        ),
        expect_exit(
            [sys.executable, "skills/proof-plan/scripts/validate_proof.py", "examples/blocked.json"],
            1,
        ),
        expect_exit(
            [sys.executable, "skills/proof-plan/scripts/validate_proof.py", "examples/production-blocked.json"],
            1,
        ),
        expect_exit(
            [
                sys.executable,
                "skills/proof-plan/scripts/validate_proof.py",
                "examples/signup-app/evidence-after-tests.json",
            ],
            1,
        ),
        expect_exit(
            [
                sys.executable,
                "skills/proof-plan/scripts/validate_proof.py",
                "examples/dogfood/razor.json",
            ],
            1,
        ),
        expect_exit(
            [
                sys.executable,
                "skills/proof-plan/scripts/validate_proof.py",
                "examples/dogfood/uchex.json",
            ],
            1,
        ),
    ]
    failed = [check for check in checks if not check["ok"]]
    skipped = sum(check["skipped"] for check in checks)
    report = {
        "status": "blocked" if failed else "self_check_passed",
        "failed": len(failed),
        "skipped": skipped,
        "checks": [
            {
                "command": " ".join(check["command"]),
                "exit": check["exit"],
                "ok": check["ok"],
                "skipped": check["skipped"],
            }
            for check in checks
        ],
        "limitation": "Self-check proves local fixtures and layout only. It does not prove a host loaded ProofLab or that a real app is production-ready. A skipped host-limited test is reported as skipped, not blocked.",
    }
    print(json.dumps(report, indent=2))
    if failed:
        for check in failed:
            sys.stderr.write(check["stdout"])
            sys.stderr.write(check["stderr"])
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())
