---
name: proof-review
description: "Use when a builder claims done, when reviewing evidence or a code change independently, or when checking whether a test actually proves the requested outcome."
license: MIT
compatibility: Designed for coding assistants that can read local skill files. No network or extra packages required.
---
# Independent proof review
If the user wants a fresh reviewer and separate agent/chat is available and authorized, provide only the objective, acceptance criteria, changed artifacts, reproducible evidence and relevant constraints, not the builder's conclusions. Ask for the strongest disconfirming evidence and defects first. Never claim independence if the same session merely reviews its own work; label that a self-review and request a fresh review when needed.
- Check reproducibility, source provenance, actual scope and assumptions. Verify the test is testing behavior rather than reimplementing the same expression. Look for circular assertions, stale data, leaked labels, fixture-only success, missing negative paths and skipped tests.
- Reconcile every material claim to evidence. Tests passed != deployed; deployed != customer outcome; customer interest != payment; simulated markout != trading profitability.
- Risk-review one-way doors. Require explicit scope and approval for irreversible/external actions and a separate test of safeguards. Do not send, delete, deploy, trade, pay or publish based on a review.
- Classify findings as blocker / material / minor; cite location, observed vs expected, reproducer or missing evidence, corrective action and retest. Don't make up a defect without grounding; label potential concerns.
- Verdict: ACCEPT within proven scope, REJECT on failed requirement, or NOT PROVEN on missing/ambiguous evidence. If builder and reviewer disagree, preserve both positions and identify the cheapest discriminating experiment. Do not declare an independent pass unless a real separate review occurred.
Use [scenario checks](references/scenarios.md) to test the method and compare before future revisions.
