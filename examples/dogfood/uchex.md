# Dogfood: UcheX

Machine-readable evidence for the checker: [uchex.json](uchex.json). That record is blocked on purpose. It does not prove the later UcheX tree.

Read-only review of `Freshman-algo/UcheX` at `f64663c291bdc8c0c779f9952aeb99966fe81e54` (`Document the measured spread, RX2 report command, and the unchanged STOP gate.`). Nothing was pushed to that repository.

UcheX is a private Python research lab with a stop-or-go gate, holdout seal, cash reconciliation, and a local Control Center. ProofLab was applied as a research-evidence and production-readiness review, adapted to a lab rather than a customer web app.

## What was run

- Read `AGENTS.md`, `README.md`, `docs/AGENT_POLICY.md`, `lab/gate.py`, `CHANGELOG.md`, and `plugin.json`.
- `python3 -B lab/gate.py` → exit 1. Crash: `numpy` 1.26.4 has no `trapezoid` (`lab/spa.py:92`). The README claim that the gate returns STOP was not reproduced in this environment.
- Holdout refusal did work when invoked through a test path: January 2027 window returned STOP / sealed, exit 2.
- `python3 -B tests/test_uchex.py` and runner-lock tests passed. `tests/test_center.py` and `tests/test_workbench.py` failed to import (`gate_health` missing; `pandas` missing).
- Lab unit tests: many passed; SPA tests failed on `np.trapezoid`; `test_stats_family` failed on missing pandas.
- `python3 -B skills/uchex-operator/scripts/reconcile.py tests/fixtures/cash.csv` → exit 0. Totals match the README cash example: R400 received, R50 refunded, R100 costs, R350 net receipts.
- `python3 -B control_center/check.py python` → exit 1, `No module named 'gate_health'`.
- GitHub Actions: no workflow runs.

## Verdict

**NOT PROVEN** as a one-command research lab on a clean checkout. The STOP decision and January seal are the right research posture. The documented gate command did not complete here, CI is absent, and the Control Center depends on a sibling Razor folder.

## P0

### P0-1. The documented stop-or-go command crashes on the NumPy version present here

- Evidence: `README.md:9` says `python -B lab/gate.py` returns STOP. This run exited 1 with `AttributeError: module 'numpy' has no attribute 'trapezoid'` from `lab/spa.py:92`.
- Why it matters: the gate is the lab's main safety decision. A crash is not a STOP verdict.
- Fix: pin NumPy in a requirements file and use a compatibility call (`np.trapezoid` if present, otherwise `np.trapz`). Add a test that `lab/gate.py` exits 1 and prints `"decision": "STOP"` on the saved summaries. Until that command succeeds, treat the README STOP claim as unreproduced in this environment.

## P1

### P1-1. No CI

- Evidence: no `.github/` directory; GitHub Actions run count is 0.
- Fix: add CI that installs pinned dependencies and runs the lab tests, `lab/gate.py`, holdout refusal, and the cash reconcile fixture.

### P1-2. Standalone clone cannot run the documented Control Center check

- Evidence: `control_center/research_memory.py:9-10` inserts `ROOT.parent/"Razor/research"` and imports `gate_health`. `README.md:100-116` documents a sibling `Razor/` folder. This standalone clone made `control_center/check.py python` fail with `No module named 'gate_health'`.
- Fix: document the sibling requirement next to the command, or vendor/fail closed with a clear error that names the missing Razor path. CI should test both the standalone lab commands and the sibling layout.

### P1-3. Gate decision is hard-coded STOP

- Evidence: `lab/gate.py:41` sets `decision = "STOP"` after building reasons. The current saved evidence supports STOP, but the function cannot return GO even if later evidence changed.
- Fix: compute GO only when every required condition passes, and keep STOP as the default when any condition fails. Add a fixture that would be GO if the hard-code were removed, so the gate is a real decision rather than a constant.

### P1-4. Plugin manifest publishes a personal email

- Evidence: `plugin.json:4` contains `"email": "lesedimanyaka3@gmail.com"`.
- Fix: remove the email from the public-facing manifest unless the owner wants it published. Use a project contact instead.

## P2

### P2-1. No LICENSE file

- Evidence: GitHub license metadata is empty; no LICENSE file in the tree.
- Fix: add the intended private-source notice.

### P2-2. README plugin version and release packaging are easy to misread

- Evidence: `README.md:80` says the plugin source is 0.3.0, a review candidate, and that merging to main does not install a plugin. `plugin.json:30` is `0.3.0`.
- Fix: keep that warning, and add a one-line "current lab checkpoint" that matches the latest CHANGELOG entry so agents do not treat 0.3.0 as the research state.

### P2-3. Cash example passed, but revenue is still a fixture

- Evidence: reconcile output matched `README.md:168-170`. That proves the fixture math, not real receipts.
- Fix: keep fixture results labeled synthetic. Do not treat them as business revenue.

## What ProofLab could and could not do

ProofLab's cash and claim-versus-evidence rules fitted UcheX well. The production checklist did not know about sealed holdouts, sibling-repo imports, or a research STOP gate. Those had to be adapted by hand. A crashed gate command is a failed proof, not a STOP.

## Suggested next checks for UcheX agents

1. Make `lab/gate.py` run on the pinned NumPy and prove STOP with a test.
2. Add CI and a requirements pin file.
3. Make the Control Center fail with a clear missing-sibling error.
4. Replace the hard-coded STOP with a real decision rule that still defaults closed.
5. Remove the personal email from `plugin.json` if it should not be published.
