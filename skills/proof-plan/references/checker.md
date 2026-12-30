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
If irreversible is true, document explicit scope/approval evidence in approval.scope and approval.evidence; still confirm authorization outside this checker. Don't fabricate identities, approval or evidence. Run test_validate_proof.py for synthetic logic regression only.
