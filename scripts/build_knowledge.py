#!/usr/bin/env python3
# Copyright (c) 2026-2027 Uchenna Lesedi Manyaka (Uche Labs).
"""Build data/knowledge/prooflab.jsonl from recorded ProofLab facts."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "knowledge" / "prooflab.jsonl"

RECORDS = [
    {
        "id": "license-mit",
        "kind": "license",
        "source_path": "LICENSE",
        "instruction": "What license does ProofLab-UCX have now?",
        "response": "The LICENSE file is the MIT License. It states Copyright (c) 2026 Uche Algo. Copies already shared under MIT keep those rights. Relicensing is the owner's choice.",
    },
    {
        "id": "copyright-notice",
        "kind": "license",
        "source_path": "NOTICE",
        "instruction": "What copyright notice is recorded for ProofLab besides the LICENSE file?",
        "response": "NOTICE and COPYRIGHT record Copyright (c) 2026-2027 Uchenna Lesedi Manyaka (Uche Labs). Those files do not replace the MIT LICENSE.",
    },
    {
        "id": "install-self-check",
        "kind": "howto",
        "source_path": "docs/howto/install.md",
        "instruction": "How do I check a ProofLab checkout after install?",
        "response": "From the repository root run python3 scripts/self_check.py and python3 scripts/verify_install.py. Layout checks do not prove a host loaded the plugin.",
    },
    {
        "id": "self-check-skipped",
        "kind": "rule",
        "source_path": "scripts/self_check.py",
        "instruction": "Does a skipped unittest fail the ProofLab self-check?",
        "response": "No. self_check.py reports skipped tests in the skipped field. A skip is not treated as blocked. The self-check exits 0 only when every required check matches its expected exit code.",
    },
    {
        "id": "proof-plan-exit",
        "kind": "rule",
        "source_path": "skills/proof-plan/scripts/validate_proof.py",
        "instruction": "What does checker exit 0 mean?",
        "response": "Exit 0 means the evidence record is structurally ready for review. It does not prove the evidence is true, that the reviewer is independent, or that the app is safe to ship.",
    },
    {
        "id": "proof-plan-pass-match",
        "kind": "rule",
        "source_path": "skills/proof-plan/references/checker.md",
        "instruction": "When does the checker reject a pass criterion?",
        "response": "It rejects a pass criterion whose actual value does not match expected, or whose actual or evidence is a placeholder such as none, n/a, or not measured.",
    },
    {
        "id": "claim-unproven",
        "kind": "rule",
        "source_path": "scripts/claim_board.py",
        "instruction": "What happens to a claim that has no evidence?",
        "response": "The claim board marks it UNPROVEN. A SUPPORTED verdict without present evidence is rewritten to UNPROVEN. UNPROVEN is never shown as green.",
    },
    {
        "id": "claim-transcript",
        "kind": "limit",
        "source_path": "docs/howto/claim-board.md",
        "instruction": "Can a YouTube transcript make a spoken result SUPPORTED?",
        "response": "A transcript can support the claim that the source contains a quote. The claim that the spoken result is independently true stays UNPROVEN.",
    },
    {
        "id": "research-intake-transcript",
        "kind": "limit",
        "source_path": "skills/research-intake/SKILL.md",
        "instruction": "What does a transcript prove in research intake?",
        "response": "A transcript can establish what a speaker said, not that the assertion is true. ProofLab does not download YouTube videos. It works on supplied transcripts, articles, reports, and notes.",
    },
    {
        "id": "plugin-not-agent",
        "kind": "limit",
        "source_path": "skills/prooflab-operator/SKILL.md",
        "instruction": "Is the ProofLab plugin an autonomous agent?",
        "response": "No. The operator skill says a plugin authored as skills is not an always-running autonomous system. It does not grant permission to deploy, pay, publish, or send.",
    },
    {
        "id": "plugin-routing",
        "kind": "howto",
        "source_path": "skills/prooflab-operator/SKILL.md",
        "instruction": "Which skill should handle a new transcript?",
        "response": "Route new transcripts and claims to research-intake. Use proof-plan for acceptance criteria, production-readiness for a prototype that must take real users, and scripts/claim_board.py for scored dashboard claims.",
    },
    {
        "id": "dogfood-blocked",
        "kind": "history",
        "source_path": "examples/dogfood/razor.json",
        "instruction": "Why does the Razor dogfood JSON fail the checker?",
        "response": "examples/dogfood/razor.json records failed and not-run criteria from the read-only review of Razor commit e93e0b5c, plus a pending review. The checker exits 1. That blocked result is intentional.",
    },
    {
        "id": "dogfood-uchex-blocked",
        "kind": "history",
        "source_path": "examples/dogfood/uchex.json",
        "instruction": "What does the UcheX dogfood JSON record?",
        "response": "It records the read-only review of UcheX commit f64663c. The gate command failed in that review environment, the holdout refusal passed, and real revenue was not measured. The checker exits 1.",
    },
    {
        "id": "windows-symlink-skip",
        "kind": "howto",
        "source_path": "docs/howto/windows.md",
        "instruction": "What should happen on Windows if symlink creation is refused?",
        "response": "test_symlink_rejected skips when symlink creation raises OSError or NotImplementedError. The checker still refuses symlink evidence paths. self_check.py reports the skip and does not treat it as blocked.",
    },
    {
        "id": "windows-command",
        "kind": "howto",
        "source_path": ".github/workflows/test.yml",
        "instruction": "How does CI run the self-check on Windows?",
        "response": "The windows-latest job uses Python 3.12 and runs python -B scripts/self_check.py.",
    },
    {
        "id": "no-third-party-libs",
        "kind": "license",
        "source_path": "THIRD_PARTY.md",
        "instruction": "Does ProofLab vendor third-party libraries?",
        "response": "No. The Python programs import only the Python 3 standard library. CI uses actions/checkout and actions/setup-python, which are not copied into this repository.",
    },
    {
        "id": "names-not-registered-claim",
        "kind": "license",
        "source_path": "TRADEMARK.md",
        "instruction": "Does ProofLab claim that ProofLab or Uche Labs is a registered trademark?",
        "response": "No. TRADEMARK.md says those are names used by the owner and does not claim that either name is registered.",
    },
    {
        "id": "status-handoff",
        "kind": "howto",
        "source_path": "docs/STATUS.md",
        "instruction": "Where should an agent start, and what should it update at the end of a session?",
        "response": "Start here: read docs/STATUS.md. End of session: update docs/STATUS.md and the knowledge records. Record only checks that actually ran.",
    },
    {
        "id": "status-template",
        "kind": "howto",
        "source_path": "templates/STATUS.template.md",
        "instruction": "What handoff file can another project reuse?",
        "response": "Copy templates/STATUS.template.md to that project's docs/STATUS.md. Fill in the date, commit, proven items, unproven items, next steps, and session log.",
    },
    {
        "id": "agents-md-codex",
        "kind": "howto",
        "source_path": "AGENTS.md",
        "instruction": "What should Codex read first in the ProofLab repository?",
        "response": "Read root AGENTS.md. It points to the how-to docs, claim-board rules, schemas, knowledge records, and the Linux and Windows test commands.",
    },
    {
        "id": "agents-proof-template",
        "kind": "howto",
        "source_path": "templates/AGENTS.proof.md",
        "instruction": "How can another project make Codex or Cursor prove claims with ProofLab?",
        "response": "Copy templates/AGENTS.proof.md into that project's AGENTS.md, set PROOFLAB_ROOT, and require the agent to name the claim, run the matching ProofLab check, and report SUPPORTED, CONTRADICTED, or UNPROVEN.",
    },
    {
        "id": "agents-verdict-rules",
        "kind": "rule",
        "source_path": "AGENTS.md",
        "instruction": "Which claim verdicts may an agent use?",
        "response": "Only SUPPORTED, CONTRADICTED, or UNPROVEN. UNPROVEN is never shown as green. SUPPORTED needs real evidence. Research intake proves what a source said, not that the source is true.",
    },
    {
        "id": "agents-knowledge-lesson",
        "kind": "rule",
        "source_path": "AGENTS.md",
        "instruction": "What should an agent do after learning a ProofLab lesson?",
        "response": "Add a knowledge record for that lesson, then rebuild and validate the knowledge file. Keep the MIT LICENSE and the copyright headers.",
    },
    {
        "id": "qualification-engine-match",
        "kind": "rule",
        "source_path": "scripts/claim_board.py",
        "instruction": "When can the claim board mark the current Razor tree fully qualified as SUPPORTED?",
        "response": "Only when QUALIFICATION.md names the qualified commit and the Razor .mq5, .mqh, .ini, and .set files still match that commit. Docs-only drift is accepted. An engine-file change needs requalification. Without that proof the claim is not SUPPORTED.",
    },
    {
        "id": "claim-safe-execution",
        "kind": "limit",
        "source_path": "scripts/claim_board.py",
        "instruction": "Can tester traces prove that Razor executes safely?",
        "response": "No. The claim board keeps Razor executes safely UNPROVEN when only tester traces or qualification text are present. Live or demo safety is outside that record.",
    },
    {
        "id": "gate-stop-claim",
        "kind": "rule",
        "source_path": "scripts/claim_board.py",
        "instruction": "When is UcheX gate says STOP supported?",
        "response": "When gate JSON has decision STOP. GO contradicts that claim. If lab/gate.py cannot run, the claim is UNPROVEN and the reason names the failure and --uchex-python. A STOP decision is a research stop, not a trading approval.",
    },
    {
        "id": "uchex-python-option",
        "kind": "howto",
        "source_path": "docs/howto/claim-board.md",
        "instruction": "Which Python runs UcheX lab/gate.py from the claim board?",
        "response": "Pass --uchex-python PATH. If it is omitted, the claim board looks for a UcheX .venv or venv interpreter, then uses the current interpreter. ProofLab's own interpreter may lack numpy.",
    },
    {
        "id": "invention-not-filing",
        "kind": "history",
        "source_path": "docs/INVENTION_DISCLOSURE.md",
        "instruction": "Is docs/INVENTION_DISCLOSURE.md a patent filing?",
        "response": "No. It is a dated factual record of what the repository contains, with commits as date proof. It is not a legal filing.",
    },
]


def source_commit(path):
    result = subprocess.run(
        ["git", "log", "-1", "--format=%H", "--", path],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    commit = result.stdout.strip()
    if commit:
        return commit
    head = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return head.stdout.strip()


def build():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    lines = []
    for item in RECORDS:
        record = dict(item)
        record["source_commit"] = source_commit(item["source_path"])
        lines.append(json.dumps(record, ensure_ascii=True, sort_keys=True))
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(lines)


def main():
    count = build()
    print(json.dumps({"status": "built", "count": count, "path": str(OUT.relative_to(ROOT))}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
