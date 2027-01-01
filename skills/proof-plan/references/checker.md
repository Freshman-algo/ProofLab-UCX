# Optional local evidence-record checker
When a shell is available and the user authorizes a local proof workflow, run the bundled Python 3 standard-library checker as:
python3 path/to/scripts/validate_proof.py evidence.json
python3 path/to/scripts/validate_proof.py evidence.json --format text
It checks record completeness, required statuses, internal consistency and obvious placeholders. Exit 0 means structurally ready for a review, not true or factually verified. Exit 1 means blockers or malformed evidence. It cannot inspect real screenshots/logs, verify independence, validate approvals, or decide to take action. Resolve evidence in its original source separately.

The checker rejects:
- a `pass` criterion whose `actual` does not match `expected` after trimming
- placeholder `actual` or `evidence` on a `pass` criterion, such as `none`, `n/a` or `not measured`
- duplicate JSON keys, which would otherwise hide a `fail` or `reject`
- irreversible work unless review is required and a distinct reviewer accepted it
- irreversible work unless `approval.status` is exactly `approved` with non-empty scope and evidence
- self-review that differs from the builder only by case, spacing, punctuation or format characters
- `production_required` true unless review is required and the six production gates (`tests`, `secrets`, `error_handling`, `logging`, `deploy`, `rollback`) are present, marked `pass`, and carry a non-placeholder check and evidence pointer
- `production_required` true unless `scope.accounts`, `scope.public_endpoint`, `scope.persistent_data` and `scope.payments` are explicit booleans
- a true scope flag unless the matching extra gate is present and passed: `auth`, `rate_limits`, `backups` or `payments_safety`
- symlink paths, directories, files over 1 MiB, and files that are not UTF-8 or UTF-16 JSON

Status values are exact and case-sensitive: criterion `pass`, review `accept`, approval `approved`. `PASS` is blocked.

Example synthetic record:
{
  "objective": "Test a disposable form",
  "environment": "isolated fixture",
  "version": "fixture-1",
  "builder": "builder-example",
  "criteria": [
    {"id":"C1","expected":"one record","actual":"one record","status":"pass","evidence":"fixture.log:1"}
  ],
  "review_required": true,
  "review": {"reviewer":"reviewer-example","status":"accept","evidence":"review.md"},
  "irreversible": false
}
If irreversible is true, set `review_required` to true and document approval as `approval.status`, `approval.scope` and `approval.evidence`. A filled approval object is not real-world authorization. Don't fabricate identities, approval or evidence. Run `python3 -m unittest discover -s skills/proof-plan/scripts -p 'test_*.py'` for synthetic logic regression only.
