# ProofLab agent notes

ProofLab is for vibe coders: a prototype is easy, production is hard. It is also a plugin of skills. It does not deploy, pay, publish, or trade.

Read the cited files. Do not invent results. Report only checks that actually ran.

Start here: read `docs/STATUS.md`.

## What to read

- Handoff status: `docs/STATUS.md`

- How-to index: `docs/howto/README.md`
- Install: `docs/howto/install.md`
- Self-check: `docs/howto/self-check.md`
- Proof-plan checker: `docs/howto/proof-plan.md`
- Claim board: `docs/howto/claim-board.md` and `docs/CLAIM_BOARD.md`
- Research intake: `docs/howto/research-intake.md`
- Plugin use: `docs/howto/plugin.md`
- Windows notes: `docs/howto/windows.md`
- Agent template: `docs/howto/agents.md` and `templates/AGENTS.proof.md`
- Decision history: `docs/DECISIONS.md`
- Claim-board schema: `schemas/claim-board.schema.json`
- Knowledge-record schema: `schemas/knowledge-record.schema.json`
- Knowledge records: `data/knowledge/README.md` and `data/knowledge/prooflab.jsonl`
- Operator skill: `skills/prooflab-operator/SKILL.md`

## Test commands

Linux or macOS, from the repository root:

```sh
python3 scripts/self_check.py
python3 -m unittest discover -s skills/proof-plan/scripts -p 'test_*.py'
python3 -m unittest discover -s scripts -p 'test_*.py'
python3 -m unittest discover -s examples/signup-app -p 'test_*.py'
python3 scripts/validate_knowledge.py
```

Windows, from the repository root:

```sh
python scripts/self_check.py
python -m unittest discover -s skills/proof-plan/scripts -p "test_*.py"
python -m unittest discover -s scripts -p "test_*.py"
python -m unittest discover -s examples/signup-app -p "test_*.py"
python scripts/validate_knowledge.py
```

`scripts/self_check.py` is the full local check. On Windows, a skipped symlink test is reported as skipped, not blocked. See `docs/howto/windows.md`.

## Rules

- Claim-board verdicts are only `SUPPORTED`, `CONTRADICTED`, or `UNPROVEN`.
- `UNPROVEN` is never shown as green.
- `SUPPORTED` needs real evidence. A claim without evidence stays `UNPROVEN`.
- Research intake can prove what a source said. It does not prove that the source is true.
- Keep the MIT `LICENSE` unchanged unless the owner chooses a new license.
- Keep the copyright headers on source files.
- Add a knowledge record for each lesson, then run `python3 scripts/build_knowledge.py` and `python3 scripts/validate_knowledge.py`.
- End of session: update `docs/STATUS.md` and the knowledge records.

## Limits

The proof-plan checker validates evidence-record structure. Exit 0 does not prove the evidence is true or that an app is safe to ship.

The claim board can score local traces, qualification text, gate output, CI records, transcripts, and articles. A transcript or article can support a quote. It cannot by itself mark the underlying result `SUPPORTED`.
