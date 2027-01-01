# Dogfood ProofLab on Razor and UcheX

The written reviews are:

- `examples/dogfood/razor.md`
- `examples/dogfood/uchex.md`

The matching checker records are:

- `examples/dogfood/razor.json`
- `examples/dogfood/uchex.json`

## What those files record

The Razor review is a read-only review of `Freshman-algo/MK-1-Razor-Agent-EA` at `e93e0b5c85f218a773f6e857c6343d7869aa55e4`. The UcheX review is a read-only review of `Freshman-algo/UcheX` at `f64663c291bdc8c0c779f9952aeb99966fe81e54`.

Both reviews record a NOT PROVEN verdict for the commit they inspected. Later commits in those repositories are outside those two reviews.

## Checker commands

```sh
python3 skills/proof-plan/scripts/validate_proof.py examples/dogfood/razor.json --format text
python3 skills/proof-plan/scripts/validate_proof.py examples/dogfood/uchex.json --format text
```

Both commands exit 1. The records contain failed or not-run criteria and a pending review. That blocked result is intentional.

## How to read the result

A blocked dogfood record means the checker found incomplete proof in that historical review. It does not re-audit the current Razor or UcheX trees.

`docs/WORKFLOW.md` is the owner checklist that came out of the same dogfood pass: brief the agent, demand the command and exit code, verify before merge, and keep safety guards.
