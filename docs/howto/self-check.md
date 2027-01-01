# Run the self-check

Command, from the repository root:

```sh
python3 scripts/self_check.py
```

`scripts/self_check.py` runs these checks and expects the listed exit codes:

| Check | Expected exit |
| --- | --- |
| proof-plan unittests | 0 |
| `scripts/test_*.py` | 0 |
| `scripts/claim_board.py examples/claim-board/board.json` | 0 |
| signup, checkout, and backup example tests | 0 |
| `scripts/verify_install.py` | 0 |
| `scripts/check_evals.py` | 0 |
| `scripts/validate_knowledge.py` | 0 |
| `examples/structure-ready.json` | 0 |
| `examples/production-ready.json` | 0 |
| `examples/blocked.json` | 1 |
| `examples/production-blocked.json` | 1 |
| `examples/signup-app/evidence-after-tests.json` | 1 |
| `examples/dogfood/razor.json` | 1 |
| `examples/dogfood/uchex.json` | 1 |

The JSON report includes `status`, `failed`, `skipped`, and one row per check.

- `self_check_passed` means every required check matched its expected exit.
- `blocked` means at least one required check did not.
- `skipped` counts unittest skips. A skip is not a failure.

CI runs this command on Ubuntu with Python 3.11 and 3.12, and on `windows-latest` with Python 3.12.

The self-check proves local fixtures and layout only. It does not prove a host loaded ProofLab or that a real app is ready to ship.
