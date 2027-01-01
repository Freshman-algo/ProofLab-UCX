# Proof with ProofLab

Copy this block into a project's `AGENTS.md` when Codex or Cursor should prove claims with ProofLab.

ProofLab checkout: set `PROOFLAB_ROOT` to the local ProofLab repository.

## Handoff

Start here: read `docs/STATUS.md`. If that file does not exist, copy `templates/STATUS.template.md` from the ProofLab checkout.

End of session: update `docs/STATUS.md` and the knowledge records. Record the date, commit, proven items, unproven items, and next steps. Do not invent a passing check.

## Before saying done

1. Name the claim in one sentence.
2. Point to the evidence file, command, or source.
3. Run the matching ProofLab check.
4. Report the verdict and what is still unproven.

Do not say a claim is proven because a demo looked finished.

## Commands

Linux or macOS:

```sh
python3 "$PROOFLAB_ROOT/scripts/self_check.py"
python3 "$PROOFLAB_ROOT/skills/proof-plan/scripts/validate_proof.py" path/to/evidence.json --format text
python3 "$PROOFLAB_ROOT/scripts/claim_board.py" --format text
```

Windows:

```sh
python "%PROOFLAB_ROOT%\scripts\self_check.py"
python "%PROOFLAB_ROOT%\skills\proof-plan\scripts\validate_proof.py" path\to\evidence.json --format text
python "%PROOFLAB_ROOT%\scripts\claim_board.py" --format text
```

Use the proof-plan checker for an evidence JSON record. Use the claim board for project claims, traces, gate output, CI records, transcripts, and articles.

## Verdict rules

- Use only `SUPPORTED`, `CONTRADICTED`, or `UNPROVEN`.
- Never show `UNPROVEN` as green.
- Mark `SUPPORTED` only when real evidence matches the claim.
- A missing check stays `UNPROVEN`.
- A transcript or article can prove what the source said. It does not prove that the statement is true.

## After a lesson

Add a knowledge record for the lesson, using `schemas/knowledge-record.schema.json` from the ProofLab checkout. Do not put secrets, emails, or account numbers in that record.
