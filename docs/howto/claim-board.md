# Score claims with the claim board

The command is `scripts/claim_board.py`. The schema is `schemas/claim-board.schema.json`. The short note is `docs/CLAIM_BOARD.md`.

## Commands

```sh
python3 scripts/claim_board.py examples/claim-board/board.json --format text
python3 scripts/claim_board.py --razor /path/to/Razor --uchex /path/to/UcheX --evidence /path/to/rx2-folder --ci ci.json --format text
```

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
- "Razor executes safely" stays `UNPROVEN` when only tester or qualification text is present. The code treats live or demo safety as outside that record.
- Gate JSON with `"decision": "STOP"` supports "UcheX gate says STOP". `"GO"` contradicts that claim. Missing gate output is `UNPROVEN`.
- A CI claim is `UNPROVEN` when no CI record is supplied. `success` supports the recorded-run claim. `failure`, `cancelled`, `timed_out`, and `startup_failure` contradict it.
- A transcript or article can support "the source contains this quote" when the quote is present. The claim that the spoken or published result is independently true stays `UNPROVEN`.

`UNPROVEN` is never a green result.
