# Invention disclosure record

Date of this record: 2027-01-01.

This is a dated factual note of what this repository contains. It is not a patent filing, not a legal opinion, and not a claim that any item is patentable.

## Repository

- Name: ProofLab-UCX
- Public GitHub repository: `Freshman-algo/ProofLab-UCX`
- Current license file: MIT License, `Copyright (c) 2026 Uche Algo`
- First commit: `d100168` on 2026-12-30
- Public framework commit: `877b64c` on 2026-12-30, subject "Release ProofLab UCX public framework v0.2.0"

## What the code does

These items are present in the tree at commit `ba0de23` and earlier:

1. Seven skill workflows under `skills/`: research-intake, proof-plan, production-readiness, proof-review, agent-rules, business-evidence, and prooflab-operator.
2. A standard-library evidence checker, `skills/proof-plan/scripts/validate_proof.py`, that checks record structure and internal consistency. Exit 0 means structure is ready for review. The checker states that it does not establish authenticity, independence, authorization, or outcome.
3. Production gates for tests, secrets, error handling, logging, deploy, and rollback, plus auth, rate limits, backups, or payments safety when the matching scope flag is true. Added across `e25376e`, `2335013`, and later fixture commits.
4. A claim board, `scripts/claim_board.py`, added in `665acb1`. Verdicts are `SUPPORTED`, `CONTRADICTED`, or `UNPROVEN`. Missing evidence is `UNPROVEN`. A transcript or article can support a quote check, not the underlying result.
5. Research-intake rules that treat transcripts and articles as sources. The skill states that a transcript can establish what a speaker said, not that the assertion is true.
6. Dogfood reviews of Razor and UcheX in `examples/dogfood/`, added in `2befafa`, with blocked checker records added in `a7bd8f1`.
7. A Windows self-check path that skips symlink creation when the host cannot create a link, added in `084d88e`, with a `windows-latest` CI job in `4423eac`.

## Date proof

The commits above are the date proof for this record. Commit timestamps from `git log --date=iso`:

- `d100168` 2026-12-30 14:10:01 +0200
- `877b64c` 2026-12-30 14:53:01 +0200
- `665acb1` 2027-01-01 21:10:59 +0000
- `084d88e` 2027-01-01 21:32:59 +0000
- `ba0de23` 2027-01-01 21:32:59 +0000

## Limits

This note does not compare ProofLab with other products. It does not claim novelty over prior art. It does not change `LICENSE`.
