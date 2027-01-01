# Use ProofLab from AGENTS.md

Codex reads a root `AGENTS.md`. ProofLab's own file is `AGENTS.md`.

Any other project can copy `templates/AGENTS.proof.md` into its own `AGENTS.md`. That template tells Codex or Cursor to prove claims with ProofLab instead of treating a finished demo as proof.

## ProofLab itself

Root `AGENTS.md` points at the how-to docs, schemas, knowledge records, and test commands. It also states the claim-board rules:

- verdicts are only `SUPPORTED`, `CONTRADICTED`, or `UNPROVEN`
- `UNPROVEN` is never shown as green
- `SUPPORTED` needs real evidence
- research intake proves what a source said, not that the source is true

## Another project

1. Keep a local ProofLab checkout.
2. Set `PROOFLAB_ROOT` to that checkout.
3. Copy `templates/AGENTS.proof.md` into the project's `AGENTS.md`, or append it.
4. Ask the agent to name the claim, run the matching ProofLab command, and report the verdict.

The template does not install ProofLab and does not prove a host loaded the plugin.

## Handoff

Start each session by reading `docs/STATUS.md`. End each session by updating `docs/STATUS.md` and the knowledge records.

`templates/STATUS.template.md` is the blank handoff file for another project. Copy it to that project's `docs/STATUS.md` and fill in only facts from the last session.
