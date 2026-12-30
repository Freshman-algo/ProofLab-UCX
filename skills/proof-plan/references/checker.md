# Optional local evidence-record checker
When a shell is available and the user authorizes a local proof workflow, run the bundled Python 3 standard-library checker as:
python path/to/scripts/validate_proof.py evidence.json
It checks the record and required statuses. Exit 0 means structurally ready for a review, not true or factually verified. Exit 1 means blockers or malformed evidence. It cannot inspect real screenshots/logs, verify independence, validate approvals, or decide to take action. Resolve evidence in its original source separately.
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
Exact values: criteria status `pass`, `fail`, `not-run` or `blocked` (only `pass` clears); review status `accept`, `reject` or `pending`. Placeholders such as "none" or "not measured" do not count as actual results or evidence. When review_required is false, irreversible is false and no review record is supplied, output shows review_skipped true. If a review is supplied it must still be distinct, complete and accepted; malformed, rejected and pending reviews block. Builder/reviewer labels cannot be obvious placeholders. Identity strings are not authentication. If irreversible is true, review is mandatory and approval needs status `approved`, scope and evidence; still confirm authorization outside this checker. Don't fabricate identities, approval or evidence. Run test_validate_proof.py for synthetic logic regression only.

**Migration from 0.2.0:** irreversible records with only approval.scope and approval.evidence now block until an explicit approval.status is supplied. Verify the original authorization first; never auto-upgrade an old record to approved. No factual claim, authority, or evidence authenticity is established by this checker.
