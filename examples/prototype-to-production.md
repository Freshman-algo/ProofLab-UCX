# Worked example: signup form from prototype to production

This walkthrough is synthetic. It shows the ProofLab path; it does not prove that any real signup form works.

## Starting claim

A builder says: "The signup form is done. The preview looks right and the unit tests pass."

That claim is prototype evidence only. No one has submitted the form.

## Step 1. Proof plan

- Outcome: a visitor can create exactly one account from the signup form.
- Fatal assumption: the preview and unit tests stand in for a real submission.
- Smallest test: submit the form once in an isolated fixture and count the stored records.
- Not proven yet: duplicate email, timeout, secrets, logs, deploy, rollback.

## Step 2. Prototype check

Run the submission in a disposable fixture. Record actual vs expected. If the form was not submitted, the criterion stays `not-run`. See `examples/blocked.json` for that shape.

## Step 3. Production checklist

Walk `skills/production-readiness/references/checklist.md`:

1. tests: journey plus one failure path
2. secrets: names and locations only; never paste secret values
3. error_handling: timeout or failed write leaves no partial account
4. logging: redacted error with a request id
5. deploy: named staging target, version and health check
6. rollback: previous version restored and health-checked

## Step 4. Evidence record

- Blocked production fixture: `examples/production-blocked.json`
- Ready-for-review production fixture: `examples/production-ready.json`

```sh
python3 skills/proof-plan/scripts/validate_proof.py examples/production-blocked.json
python3 skills/proof-plan/scripts/validate_proof.py examples/production-ready.json
```

The blocked fixture must exit 1. The ready fixture may exit 0, which still means structure only.

## Step 5. Review and stop conditions

A distinct reviewer repeats the journey and the rollback check. If deploy would touch real users, stop for explicit approval. ProofLab does not deploy, publish or declare the app production-ready by itself.
