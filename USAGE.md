# Use ProofLab

ProofLab is a plugin of skills. After the host can read those skills, use it like this.

## First prompt

> Read `skills/prooflab-operator/SKILL.md`. Use ProofLab on this task: [goal]. Say what is proven, what is not, and the smallest next check. Do not deploy, pay, publish or send anything.

## If the demo already works

> Read `skills/production-readiness/SKILL.md`. This prototype looks done. Check tests, secrets, error handling, logging, deploy, rollback, and any auth, rate-limit, backup or payment risks. Give a NOT PROVEN verdict if a required gate was not run.

## Score project claims

```sh
python3 scripts/claim_board.py examples/claim-board/board.json --format text
```

A claim without evidence prints UNPROVEN. A transcript quote can be checked against the transcript. That check does not prove the spoken result.

## Check an evidence file

```sh
python3 skills/proof-plan/scripts/validate_proof.py path/to/evidence.json --format text
```

Exit 0 means the record is structurally ready for review. It does not mean the app is safe to ship.

## Practise on the fixtures

- Signup, auth and rate limits: `examples/signup-app`
- Payment retry safety: `examples/checkout-app`
- Full local check: `python3 scripts/self_check.py`
