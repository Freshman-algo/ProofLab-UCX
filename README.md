# ProofLab UCX

**Research eliminates confident noise. Build. Prove. Learn.**

ProofLab is a lightweight, open-source research and verification framework for humans and AI-assisted teams. It helps you challenge a premise, define observable acceptance criteria, verify evidence, turn recurring failures into regression checks, and measure actual business outcomes. It is not an autonomous agent or an execution service.

## Why use it?

A build passing is not proof of the user's outcome. A confident model is not proof of a claim. ProofLab gives you six repeatable workflows:
 
| Workflow | Use it when |
| --- | --- |
| Research Intake | Extract claims, sources, uncertainty and candidate methods |
| Proof Plan | Define done, challenge assumptions, design tests and compare model costs |
| Proof Review | Independently challenge evidence and identify missing proof |
| Agent Rules | Distill repeatable skills, reproduce failures and bound automation |
| Business Evidence | Validate customer problems, willingness to pay and measured results |
| Operator | Route tasks and prepare portable evidence checkpoints |

## Start with any coding assistant

Clone or download the repository. Ask your assistant to read the operator, the relevant skill, and its linked references. No install is required for this file-reading workflow.

## Use it in ChatGPT

These steps follow OpenAI's [packaging guide](https://developers.openai.com/plugins/build/plugins). **They have not yet been tested in ChatGPT.**

**Quickest, no install:** attach `skills/prooflab-operator/SKILL.md`, the skill you need and any linked references required for the task to a chat, then use the prompt below.

**As a local plugin (ChatGPT desktop app):**

1. Copy this folder to `~/.codex/plugins/prooflab`.
2. Create `~/.agents/plugins/marketplace.json` (if it exists, append the entry rather than replacing your marketplace). The source path is relative to the marketplace root, not the JSON file location:

```json
{
  "name": "personal",
  "plugins": [
    {
      "name": "prooflab",
      "source": {"source": "local", "path": "./.codex/plugins/prooflab"},
      "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
      "category": "Productivity"
    }
  ]
}
```

3. Restart the app, install ProofLab from the Plugins Directory and open a new chat.

## First task

> Use ProofLab. A developer says "the signup form is fixed, all tests pass". No one has submitted the form. Give the most important assumption, the smallest useful test, acceptance criteria and what remains unproven. Don't execute external actions.

A good answer says user-journey readiness is **not proven**, asks for a sandbox submission that creates exactly one record, and does not claim to have run it.

## Evidence record

```json
{
  "objective": "Check a disposable mock form",
  "environment": "isolated synthetic fixture",
  "version": "fixture-1",
  "builder": "fixture-builder",
  "criteria": [
    {
      "id": "C1",
      "expected": "one record",
      "actual": "one record",
      "status": "pass",
      "evidence": "fictional fixture.log:1"
    }
  ],
  "review_required": true,
  "review": {
    "reviewer": "fixture-reviewer",
    "status": "accept",
    "evidence": "fictional review.md"
  },
  "irreversible": false
}
```

Criteria status: `pass`, `fail`, `not-run` or `blocked`. Review status: `accept`, `reject` or `pending`. Irreversible work also needs `"approval": {"status": "approved", "scope": "...", "evidence": "..."}`. Any supplied review must be a complete distinct accepted review. Older 0.2.0 approval records lack an explicit status: verify the original authorization before migrating; do not assume approval.

## Run the checker

Requires Python 3, standard library only. From the repository root (use `python3` if `python` is missing):

```sh
python skills/proof-plan/scripts/validate_proof.py examples/structure-ready.json
python skills/proof-plan/scripts/validate_proof.py examples/blocked.json
python -m unittest discover -s skills/proof-plan/scripts -p "test_*.py"
```

The first exits 0, the second exits 1. Exit 0 means the record is well formed, **not** that the work is correct. Do not use it alone as a release gate.

## Contributing

Start with one reproducible problem. Show a minimal failing case, a narrow change, the check that proves it, and remaining uncertainty. Read [CONTRIBUTING.md](CONTRIBUTING.md). Don't send private logs, prompts or credentials.

## Scope and limitations

This is the ProofLab 0.3.0 candidate, derived from the public 0.2.0 framework. The new behavioral evaluation cases are defined in `evals/evals.json` and remain not run in a fresh host. The validator changes are exercised by the local regression tests; the ChatGPT install path is not host-tested. All examples are synthetic. The optional validator checks structure only. Workflow behavior can vary by model and host; the skills do not themselves enforce permissions, provide persistent memory, or guarantee correctness or profitability. Report only checks actually run.

Licensed under MIT. See [LICENSE](LICENSE).
