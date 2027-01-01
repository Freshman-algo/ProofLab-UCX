# Changelog

## 0.7.4 - 2027-01-01

Qualification drift check after 0.7.3. This version is not a GitHub Release and is not listed on a plugin marketplace.

- Mark "The current Razor tree is fully qualified" SUPPORTED only when the named qualified commit is present and `.mq5`/`.mqh`/`.ini`/`.set` files still match that commit.
- Accept docs-only drift. An engine-file change means the tree needs requalification.
- Add root `AGENTS.md` for Codex, plus `templates/AGENTS.proof.md` for other projects.
- Add `docs/STATUS.md` as the session handoff file, with `templates/STATUS.template.md` for other projects.

## 0.7.3 - 2027-01-01

Claim-board interpreter fix after 0.7.2. This version is not a GitHub Release and is not listed on a plugin marketplace.

- Add `--uchex-python` so UcheX `lab/gate.py` can run with the UcheX interpreter.
- Auto-detect a UcheX `.venv` or `venv` interpreter before falling back to the current interpreter.
- When the gate cannot run, keep the STOP claim UNPROVEN and name the real failure.

## 0.7.2 - 2027-01-01

Documentation and knowledge-record release after 0.7.1. This version is not a GitHub Release and is not listed on a plugin marketplace.

- Keep the existing MIT `LICENSE` unchanged.
- Add `COPYRIGHT`, `NOTICE`, `TRADEMARK.md`, and `THIRD_PARTY.md`.
- Add `docs/howto/`, `docs/DECISIONS.md`, and `docs/INVENTION_DISCLOSURE.md`.
- Add knowledge records, a shared schema, a builder, and a validator that blocks secrets, emails, and account numbers.

## 0.7.1 - 2027-01-01

Windows self-check fix after 0.7.0. This version is not a GitHub Release and is not listed on a plugin marketplace.

- Skip the symlink rejection test when the host cannot create a symlink, including Windows without Developer Mode or admin rights.
- Report skipped host-limited tests in `scripts/self_check.py` instead of treating them as blocked.
- Add a `windows-latest` CI job.
- Add machine-readable dogfood evidence JSON for the Razor and UcheX reviews. Those records stay blocked.

## 0.7.0 - 2027-01-01

Claim-board release after 0.6.1. This version is not a GitHub Release and is not listed on a plugin marketplace.

- Add `scripts/claim_board.py` to score project claims against RX2 traces, qualification records, gate JSON, CI records, transcripts and articles.
- A claim without evidence is UNPROVEN. A transcript or article can support a quote, not the underlying result.
- Add the claim-board schema, fixture board, tests, and Control Center integration notes.

## 0.6.1 - 2027-01-01

Dogfood and workflow release after 0.6.0. This version is not a GitHub Release and is not listed on a plugin marketplace.

- Add read-only dogfood findings for Razor and UcheX under `examples/dogfood/`.
- Add `docs/WORKFLOW.md` for an owner who briefs AI coding agents.
- Teach production-readiness to adapt gates for research labs and tester-only engines.
- Add a backup/restore fixture and include it in the self-check.

## 0.6.0 - 2027-01-01

Production-readiness upgrade after 0.5.0. This version is not a GitHub Release and is not listed on a plugin marketplace.

### Checker
- Production records must declare scope flags for accounts, public endpoints, persistent data and payments.
- A true scope flag requires the matching extra gate: auth, rate limits, backups or payments safety.
- `--format text` prints a plain-English verdict and blocker list.

### Examples
- Signup fixture now covers login, protected `/me` and a simple rate limit.
- Checkout fixture shows idempotent payment retries. No real money is moved.

### Plugin and docs
- Add `USAGE.md`, an onboarding skill, and a production-readiness default prompt.
- Document a VS Code/Copilot skill-copy path.

## 0.5.0 - 2027-01-01

P2 cleanup and production-practice release after 0.4.0. This version is not a GitHub Release and is not listed on a plugin marketplace.

### Checker
- Clearer errors for case-sensitive statuses, encodings, missing files and directories.
- Refuse symlink evidence paths.

### Skills and evals
- Add MIT license and compatibility fields, plus stronger skill trigger descriptions.
- Add `evals/evals.json` and `scripts/check_evals.py`. Catalog checks do not run model evals.

### Examples and self-check
- Add runnable `examples/signup-app` with journey tests.
- Add `python3 scripts/self_check.py` as the one-command local check.

### CI and docs
- CI runs the self-check on Python 3.11 and 3.12.
- README notes that ProofLab UCX is not the ZK project at prooflab.dev.
- `plugin.json` now includes a homepage URL.

## 0.4.0 - 2027-01-01

Hardening and packaging release after the v0.2.0 public framework. This version is not a GitHub Release and is not listed on a plugin marketplace.

### Checker
- Reject a `pass` criterion whose `actual` does not match `expected`.
- Reject duplicate JSON keys instead of keeping the last value.
- Require review and `approval.status` `approved` for irreversible work.
- Reject placeholder evidence, identities and production-gate checks.
- Normalize criterion IDs and reviewer/builder identity comparison.
- Return JSON on CLI failures, including deeply nested JSON.

### Install
- Document Codex, Cursor, Claude Code, file-reading and MCP verification paths in `INSTALL.md`.
- Add Claude Code and Cursor manifests plus local catalog files.
- Add `scripts/verify_install.py`. ProofLab still ships no MCP server.

### Production path
- Add the `production-readiness` skill and checklist.
- Add checker rules for tests, secrets, error handling, logging, deploy and rollback.
- Add a synthetic signup-form walkthrough and production fixtures.

### Docs and repo
- Add `QUICKSTART.md`, this changelog, `SECURITY.md` and CI for the documented checks.
- README commands use `python3`.

## 0.2.0 - 2026-12-30

Initial public framework: six skills, structure-only checker, Codex/Agent Plugins manifests.
