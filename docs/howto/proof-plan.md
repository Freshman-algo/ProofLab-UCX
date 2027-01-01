# Use the proof-plan checker

The skill is `skills/proof-plan/SKILL.md`. The checker is `skills/proof-plan/scripts/validate_proof.py`.

## What the skill asks for

Define the objective, scope, and observable acceptance criteria before treating work as done. Record commands, exit codes, and evidence pointers. Do not claim a test ran if it did not. A passing build is not proof of the user outcome.

## Checker command

```sh
python3 skills/proof-plan/scripts/validate_proof.py path/to/evidence.json
python3 skills/proof-plan/scripts/validate_proof.py path/to/evidence.json --format text
```

Exit 0 means the record is structurally ready for review. Exit 1 means the record is blocked or malformed.

## What the checker requires

From `validate_proof.py` and `skills/proof-plan/references/checker.md`:

- `objective`, `environment`, `version`, and `builder`
- at least one criterion with `id`, `expected`, `actual`, `status`, and `evidence`
- a `pass` criterion whose `actual` matches `expected`
- exact status strings: criterion `pass`, review `accept`, approval `approved`
- `review_required` and `irreversible` as explicit booleans
- a distinct reviewer when review is required
- approval with status `approved` when `irreversible` is true
- production gates when `production_required` is true: tests, secrets, error handling, logging, deploy, rollback
- scope booleans for accounts, public endpoint, persistent data, and payments, plus the matching extra gates

The checker also rejects duplicate JSON keys, symlink evidence paths, directories, files over 1 MiB, and files that are not UTF-8 or UTF-16 JSON.

## What the checker does not prove

The text report says the checker does not establish evidence authenticity, independence, authorization, or outcome. Exit 0 is not permission to ship.
