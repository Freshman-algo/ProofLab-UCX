# Claim board

ProofLab can score project claims against local files. The Control Center, or any other dashboard, should display the verdicts from this board. A claim without matching evidence is **UNPROVEN**. UNPROVEN is never green.

## What it reads

- Razor `RX2_*.done.tsv` traces
- `QUALIFICATION.md`
- UcheX `lab/gate.py` JSON
- A local CI record file
- Cited YouTube transcripts and articles, with quotes and links

A transcript or article can support the claim that a source contains a quote. It does not prove that the spoken or published result is true.

## Commands

```sh
python3 scripts/claim_board.py examples/claim-board/board.json --format text
python3 scripts/claim_board.py --razor /path/to/Razor --uchex /path/to/UcheX --evidence /path/to/rx2-folder --ci ci.json --format text
python3 scripts/claim_board.py --uchex /path/to/UcheX --uchex-python /path/to/uchex-python --format text
```

`--uchex-python` is the interpreter used to run UcheX `lab/gate.py`. If it is omitted, the claim board auto-detects a UcheX `.venv` or `venv` interpreter, then falls back to the current interpreter.

The JSON schema is [schemas/claim-board.schema.json](../schemas/claim-board.schema.json).

## Control Center integration point

The Razor Control Center lives in UcheX at `control_center/`. It should:

1. Find a sibling ProofLab checkout, or `PROOFLAB_ROOT`.
2. Run `scripts/claim_board.py` with the local Razor, UcheX and evidence folders.
3. Render each claim with its verdict and evidence pointers.
4. If ProofLab or the evidence is missing, show every affected claim as UNPROVEN.

Do not treat a green Control Center badge, a passing tester trace, or a cited video as proof of live safety or profit.
