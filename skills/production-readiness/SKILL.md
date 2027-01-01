---
name: production-readiness
description: "Use when a prototype or vibe-coded demo works and someone asks if it can take a real user, including tests, secrets, error handling, logging, deploy and rollback."
license: MIT
compatibility: Designed for coding assistants that can read local skill files. Optional checker needs Python 3.
---
# Prototype to production
A working demo is not production readiness. Use this skill after a prototype exists and before anyone treats it as ready for real users, real data or a live deploy.
1. Restate the user journey that must survive production, the current prototype evidence, and the non-goals. Keep prototype success separate from production readiness.
2. Walk [the production checklist](references/checklist.md). For each gate record status `pass`, `fail`, `not-run` or `blocked`, the check that was actually run, and an evidence pointer. Do not mark a gate passed from a plan or a screenshot alone.
3. Required gates: tests, secrets, error handling, logging, deploy and rollback. Also declare `scope.accounts`, `scope.public_endpoint`, `scope.persistent_data` and `scope.payments`. A true flag requires the matching extra gate: auth, rate limits, backups or payments safety.
If the system is a research lab, tester-only engine, or other non-web tool, adapt the gates instead of inventing web accounts. Map tests to reproducibility, secrets to credentials and private data, deploy to the actual release or qualification path, and payments to trading or cash safety. A gate that does not apply still needs evidence that it does not apply. A crashed check is a failed proof, not a pass.
4. Use isolated fixtures or a staging environment before live data. Never print secret values. Search for committed credentials by name and location, then rotate any secret that was exposed.
5. Write an evidence record with `production_required` true, the scope flags, and a `production` object for every required gate. Run the local checker if a shell is authorized. Use `--format text` when the reader wants a plain-English verdict. Exit 0 still means structure only.
6. Independent review is required for this path. Deploy, publish, payment and other irreversible steps still need explicit approval. A filled checklist is not permission to ship.
If any required gate is not-run or blocked, the verdict is NOT PROVEN for production. Name the cheapest next check.

## Worked example
Use [the signup-form walkthrough](../../examples/prototype-to-production.md) as a synthetic model of the path. It is a teaching fixture, not proof that any real app is ready.
