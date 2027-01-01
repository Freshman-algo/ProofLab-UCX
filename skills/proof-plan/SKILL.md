---
name: proof-plan
description: "Use when defining done, planning an AI-assisted build, designing user-journey tests, reproducing a defect, or producing a proof package for engineering or non-code work."
license: MIT
compatibility: Designed for coding assistants that can read local skill files. Optional checker needs Python 3.
---
# Build, then prove
Building is easy; proofing is not. Start with objective, scope, baseline, impacted users, and a precise definition of done before changing anything. Inspect existing feature map and tests; reuse applicable work. Distinguish research, prototype, integrated, verified, released and measured outcomes.
- Feature map: ID, user goal, entry point, prerequisites, success state, expected error/edge states, risk, test/owner, last evidence. Update only authorized files.
- Acceptance criteria: observable outcome, input/fixture, expected result, environment and version, test method, threshold and evidence needed. Define negative cases, boundary conditions, stale or missing data, and rollback. Never move the goalposts quietly.
- Execute only authorized reversible work with available tools. Use isolated synthetic fixtures or test environment before touching real data. Record exact commands/inputs, exit codes, screenshots, logs and artifacts with provenance; redact sensitive information. Never imply a test ran if it did not.
- Verify actual user journey independently of unit tests. Open the application and exercise relevant controls, or reconcile each material report number to source and units. For an automation test use a mock recipient or sandbox; prove the output, no duplicate effects, and safe failure. For security and finance distinguish tests from deployment/profit; no unauthorized live actions.
- Where practical, intentionally reproduce an original failure in an isolated fixture and verify that the test fails; restore fixed code and verify it passes. Keep a regression test, not just a rule.
- Evidence package: objective, commit/version, environment, criteria/results (pass/fail/not-run/blocked), evidence pointers, actual vs expected, remaining risks, independent review status, and release decision. A passing build is not proof of user value; a screenshot alone cannot prove backend behavior. No claims of completion without supporting evidence. If blocked, state missing proof and next cheapest check.
- Send irreversible sends/deletes/payments/publishing/deployments through an explicit approval gate; check audience, scope, recipient and rollback, and follow applicable approvals. Approval does not establish correctness.
For a local structured evidence bundle see [checker](references/checker.md). It validates record completeness and required statuses, not whether evidence is true. Use proof-review for fresh review.
When a prototype is being judged ready for real users, use the production-readiness skill and set `production_required` true on the evidence record. A passing prototype test is not production proof.

## Pre-build challenge and model choice
For consequential new builds, major changes, or expensive experiments, use [the premise gate](references/premise-gate.md) before implementing. Test the assumption most likely to invalidate the objective, not merely whether the proposed code works. Prefer existing capabilities or a manual baseline. Output PROCEED TO BOUNDED TEST / HOLD / STOP with evidence and renewal conditions. Research and planning alone do not authorize the next action.
When choosing models or AI workflows, use [the model evaluation protocol](references/model-evaluation.md). Do not upgrade because a leaderboard, rumored model or anecdote looks impressive.
