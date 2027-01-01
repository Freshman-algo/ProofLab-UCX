# Dogfood: MK-1 Razor Agent EA

Machine-readable evidence for the checker: [razor.json](razor.json). That record is blocked on purpose. It does not prove the later Razor tree.

Read-only review of `Freshman-algo/MK-1-Razor-Agent-EA` at `e93e0b5c85f218a773f6e857c6343d7869aa55e4` (`Raise MaxSpread default to 300 and add entry trade guards`). Nothing was pushed to that repository.

Razor is a private MQL5 trading EA and execution harness. The documented claim is tester-only, entries default off, and no live trading. ProofLab was applied as a production-readiness and proof review, adapted to a tester EA rather than a web app.

## What was run

- Read `AGENTS.md`, `README.md`, `docs/QUALIFICATION.md`, `docs/CHANGELOG.md`, and the coordinator inputs.
- `python3 -B research/check.py` → exit 1. Nine modules failed to import because `pandas` is not installed in this environment. Hash-manifest and trial-registry tests that do not need pandas passed.
- `python3 -B legacy/test_isolation.py -v` → exit 0, 4 tests.
- Secret-pattern search found guard code that looks for login/password fields in tester configs, not committed credentials.
- GitHub Actions: no workflow runs.

MQL5 compile and Strategy Tester runs were not executed here. Those remain NOT PROVEN in this review.

## Verdict

**NOT PROVEN** for a new qualification after the MaxSpread and trade-guard change. The safety posture is stronger than a typical prototype: tester-only init, `EA_ON=false`, and an explicit NO TRADE claim. The current default change is not covered by the saved qualification record.

## P0

### P0-1. Qualification record does not cover the current MaxSpread and guard change

- Evidence: `docs/QUALIFICATION.md:3` says the qualified baseline is `95dc18bf` and that the later MaxSpread change from 100 to 300 "is not part of the round 8 or round 9 results below."
- Current code: `Experts/Advisors/Mark21/MK1_Razor.mq5:60` sets `input double MaxSpread=300;`
- Why it matters: a later default and new entry guards can change eligibility. Old tester passes do not prove the current binary.
- Fix: rerun the qualification suite on the current commit, including default-off, spread eligibility at 200 and 300 points, and the new daily-loss, drawdown, rollover and spread-spike guards. Update `docs/QUALIFICATION.md` with the new commit, commands, and what is still not proven. Do not treat the old PASS table as current.

## P1

### P1-1. No CI on the repository

- Evidence: no `.github/` directory; GitHub Actions run count is 0.
- Fix: add a workflow that runs `python -B research/check.py` and `python -B legacy/test_isolation.py -v` on Python 3.12 after installing `research/requirements.txt`. Keep MT5 compile as a separate, documented Windows job if runners cannot host MetaEditor.

### P1-2. Documented Python check fails on a clean machine without pinned dependencies

- Evidence: `README.md:179` says `python -B research/check.py`. `research/requirements.txt:1-5` pins numpy, pandas, scikit-learn and scipy. This review's `research/check.py` exited 1 with `ModuleNotFoundError: No module named 'pandas'`.
- Fix: make the README install step mandatory before the check, and make CI install those pins. A missing dependency should be a documented setup failure, not an unexplained test crash.

### P1-3. Changelog still says the MaxSpread default stays 100

- Evidence: `docs/CHANGELOG.md:3` says the owner set the default to 300. `docs/CHANGELOG.md:31` still says "the code default stays 100."
- Current code: `MK1_Razor.mq5:60` is 300.
- Fix: mark the older changelog entry as historical, and state the current default is 300.

### P1-4. README checkpoint is stale relative to 1 January engine work

- Evidence: `README.md:5` still says "Research checkpoint RX-054 · 30 December 2026". `docs/CHANGELOG.md:1-3` records 1 January spread and trade-guard changes. `README.md:191` still cites the older "12 builds and 243 checks" RX-020 result as the nearby verification sentence.
- Fix: put the current engine commit, MaxSpread default, and latest qualification status at the top of the README. Keep RX-054 as research history, not as the current software checkpoint.

## P2

### P2-1. No LICENSE file

- Evidence: `.gitignore:10` allows `/LICENSE`, but `git ls-files LICENSE` returns nothing. GitHub license metadata is empty.
- Fix: add the intended private-source license or an explicit "all rights reserved / private" notice.

### P2-2. `.gitignore` ignores everything by default and does not un-ignore `AGENTS.md`

- Evidence: `.gitignore:5` is `*`. Allow-list lines 8-10 cover gitignore, README and LICENSE, not `AGENTS.md`. `AGENTS.md` is currently tracked, so it survives, but a future untracked policy file would be invisible.
- Fix: add `!/AGENTS.md`.

### P2-3. Strategy Tester qualification still leaves live and restart cases unproven

- Evidence: `docs/QUALIFICATION.md:50-56` lists live latency, real partial fills, broker session, bad-quote path, visual reload and terminal restart as not proven.
- Fix: keep those items NOT PROVEN. Do not let a tester PASS table become a live-trading claim.

## What ProofLab could and could not do

ProofLab's production gates were written for web apps. Razor needed tester-only guards, qualification freshness, and "simulation is not live profit." Those checks had to be adapted by hand. The checker can still record the adapted evidence, but it does not know about Strategy Tester qualification.

## Suggested next checks for Razor's agents

1. Requalify the current commit after MaxSpread=300 and the new entry guards.
2. Add CI for the Python checks with pinned dependencies.
3. Repair the changelog and README so they match `MaxSpread=300`.
4. Keep NO TRADE and tester-only as hard stops.
