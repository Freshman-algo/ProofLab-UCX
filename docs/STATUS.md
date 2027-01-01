# ProofLab status

Last updated: 2027-01-01
Commit: `2de92c12f591cc3dc1b2e1f7ca083a960ab4b968`

## Current state

- Version: 0.7.4
- Branch: `main`
- CI for `1ade4e6`: green on Ubuntu Python 3.11, Ubuntu Python 3.12, and Windows. Run: https://github.com/Freshman-algo/ProofLab-UCX/actions/runs/53208135695
- Claim board: `--uchex-python` runs UcheX `lab/gate.py` with a detected or explicit UcheX interpreter.
- Claim board: "The current Razor tree is fully qualified" is SUPPORTED only when the named commit is present and `.mq5`/`.mqh`/`.ini`/`.set` files still match that commit.

## Real-PC results recorded by the owner

These results were reported for earlier commits. They have not been re-run on this checkout after `1ade4e6`.

- On `d5e26b4`, without admin: self_check 16/16; proof-plan 38 passed and 1 skipped because symlink creation needs admin or Developer Mode; scripts 14; signup-app 7; knowledge validator 20 records ready.
- On `d5e26b4`, as admin: proof-plan 39/39, including `test_symlink_rejected`.
- On `9f01ace`, Windows 11 with Python 3.12.10: self_check exited 1 because `test_symlink_rejected` hit `WinError 1314`. That skip path was added in 0.7.1.

## Proven

- Local self-check on this Linux checkout exits 0 for `1ade4e6`.
- GitHub CI for `1ade4e6` is green, including `windows-latest`.
- `LICENSE` is the MIT License, `Copyright (c) 2026 Uche Algo`.
- Root `AGENTS.md` exists for Codex. `templates/AGENTS.proof.md` is the reusable proof block.
- On Razor `12c19ba` and UcheX `9c5e92d`, with no `--evidence` folder, the claim board marked "The current Razor tree is fully qualified" SUPPORTED after the engine-file comparison against `a7a85595`.

## Unproven

- No YouTube transcript has been run through research-intake.
- GitHub description is empty and topics are unset. An earlier API update attempt returned 403.
- Host loading in Codex, Cursor, Claude Code, or VS Code has not been verified here.
- A passing self-check does not prove a real app is ready to ship.
- "Razor executes safely" remains UNPROVEN. Tester qualification is not live approval.
- Real-PC retest of `1ade4e6` has not been recorded.

## Open items and next steps

1. Re-run the Windows real-PC checks on current `main` and record the commit, commands, and exit codes here.
2. Run one supplied YouTube transcript through research-intake and record what it proves and what it does not.
3. Set the GitHub description and topics only if the owner can do that in repository settings. Do not retry a 403 as if it succeeded.
4. Keep `docs/STATUS.md` and the knowledge records current at the end of each session.

## Session log

### 2027-01-01 · `f5b8feb`

- Added `docs/STATUS.md`, the AGENTS.md start/end handoff rules, and `templates/STATUS.template.md`.

### 2027-01-01 · `1ade4e6`

- Added root `AGENTS.md`, `templates/AGENTS.proof.md`, `docs/howto/agents.md`, and a path test.
- CI green, including Windows: https://github.com/Freshman-algo/ProofLab-UCX/actions/runs/53208135695

### 2027-01-01 · `22e0868`

- Claim board accepts docs-only Razor drift when engine files still match the qualified commit.
- Before that change, the qualification claim was UNPROVEN on Razor `12c19ba`. After it, the claim was SUPPORTED because engine files matched `a7a85595`.

### 2027-01-01 · `bf2a436`

- Added `--uchex-python` and a real gate-failure reason when `lab/gate.py` cannot run.

### 2027-01-01 · `d5e26b4`

- Added copyright notice files, how-to docs, and knowledge records. MIT `LICENSE` was left unchanged.
