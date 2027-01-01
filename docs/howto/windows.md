# Windows notes

These notes come from the 0.7.1 self-check change and from a Windows 11 run of ProofLab `9f01ace` that failed in `test_symlink_rejected`.

## Commands

From the repository root, use the Python launcher that exists on that machine:

```sh
python scripts/self_check.py
python skills/proof-plan/scripts/validate_proof.py examples/structure-ready.json
```

CI uses `python -B scripts/self_check.py` on `windows-latest`.

## Symlink skip

`skills/proof-plan/scripts/validate_proof.py` refuses an evidence path that is a symlink.

`test_symlink_rejected` creates a symlink and checks that refusal. On Windows, creating a symlink can raise `OSError: [WinError 1314] A required privilege is not held by the client` when the account lacks admin rights or Developer Mode.

When symlink creation raises `OSError` or `NotImplementedError`, the test skips with a reason that names the host limit. The checker still refuses symlink paths. Linux and macOS keep running the creation test when the host allows it.

`scripts/self_check.py` reports that skip in the `skipped` field. A skip is not a blocked self-check.

## UcheX gate interpreter

`scripts/claim_board.py --uchex` runs UcheX `lab/gate.py`. That script needs the UcheX Python environment, including numpy. On Windows, pass the UcheX interpreter explicitly when auto-detect does not find it:

```sh
python scripts/claim_board.py --uchex C:\path\to\UcheX --uchex-python C:\path\to\UcheX\.venv\Scripts\python.exe --format text
```

If the gate cannot run, the STOP claim stays UNPROVEN and the reason names the failure and `--uchex-python`.

## What this does not change

The skip does not disable the checker's symlink refusal. It only avoids failing the test suite on a host that cannot create the fixture link.
