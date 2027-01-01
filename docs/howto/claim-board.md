# Score claims with the claim board

The command is `scripts/claim_board.py`. The schema is `schemas/claim-board.schema.json`. The short note is `docs/CLAIM_BOARD.md`.

## Commands

```sh
python3 scripts/claim_board.py examples/claim-board/board.json --format text
python3 scripts/claim_board.py --razor /path/to/Razor --uchex /path/to/UcheX --evidence /path/to/rx2-folder --ci ci.json --format text
python3 scripts/claim_board.py --uchex /path/to/UcheX --uchex-python /path/to/UcheX/.venv/bin/python --format text
```

`--uchex` runs UcheX `lab/gate.py`. `--uchex-python` chooses the interpreter for that command. If it is omitted, the claim board looks for `UcheX/.venv/Scripts/python.exe`, `UcheX/venv/Scripts/python.exe`, `UcheX/.venv/bin/python`, then `UcheX/venv/bin/python`. If none of those files exist, it uses the current interpreter.

ProofLab's own interpreter may not have numpy. UcheX `lab/gate.py` needs numpy. If the gate cannot run, the STOP claim stays `UNPROVEN` and the reason names the real failure, for example `gate.py failed: ModuleNotFoundError: No module named 'numpy'; pass --uchex-python`.

## Verdicts

The only verdicts are `SUPPORTED`, `CONTRADICTED`, and `UNPROVEN`.

- `SUPPORTED` means the cited local evidence matches that scoped claim.
- `CONTRADICTED` means the cited evidence disagrees with the claim.
- `UNPROVEN` means the required evidence is missing, incomplete, or does not prove the claim.

A claim with no evidence cannot stay `SUPPORTED`. `claim_row()` rewrites that case to `UNPROVEN`.

## Rules in the current code

- Missing `RX2_*.done.tsv` files make "Razor RX2 tester traces are valid" `UNPROVEN`.
- A done record with `valid=1` and `reason=ok` can support that tester-trace claim. That does not prove live execution.
- An invalid done record makes the tester-trace claim `CONTRADICTED`.
- If `QUALIFICATION.md` says the current tree is pending requalification, "The current Razor tree is fully qualified" is `CONTRADICTED`.
- If the record says the tree is fully qualified, the claim is `SUPPORTED` only when the named commit is in the Razor checkout and `.mq5`, `.mqh`, `.ini`, and `.set` files still match that commit. Docs-only drift is accepted. An engine-file change is `CONTRADICTED` and needs requalification. If the commit or git comparison is missing, the claim stays `UNPROVEN`.
- "Razor executes safely" stays `UNPROVEN` when only tester or qualification text is present. The code treats live or demo safety as outside that record.
- Gate JSON with `"decision": "STOP"` supports "UcheX gate says STOP". `"GO"` contradicts that claim. If `lab/gate.py` cannot run, the claim is `UNPROVEN` and the reason states the failure and `--uchex-python`.
- A CI claim is `UNPROVEN` when no CI record is supplied. `success` supports the recorded-run claim. `failure`, `cancelled`, `timed_out`, and `startup_failure` contradict it.
- A transcript or article can support "the source contains this quote" when the quote is present. The claim that the spoken or published result is independently true stays `UNPROVEN`.

`UNPROVEN` is never a green result.
