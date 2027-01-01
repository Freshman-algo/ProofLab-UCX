# ProofLab UCX

**Research eliminates confident noise. Build. Prove. Learn.**

ProofLab is a lightweight, open-source research and verification framework for humans and AI-assisted teams. It helps you challenge a premise, define observable acceptance criteria, verify evidence, turn recurring failures into regression checks, and measure actual business outcomes. Prototype work is easy to demo; production work needs proof. ProofLab is not an autonomous agent or an execution service.

This repository is ProofLab UCX from Uche Labs. It is not the unrelated zero-knowledge benchmarking project at [prooflab.dev](https://prooflab.dev/).

## Why use it?

A build passing is not proof of the user's outcome. A confident model is not proof of a claim. ProofLab gives you seven repeatable workflows:

| Workflow | Use it when |
| --- | --- |
| Research Intake | Extract claims, sources, uncertainty and candidate methods |
| Proof Plan | Define done, challenge assumptions, design tests and compare model costs |
| Production Readiness | Take a working prototype toward real users: tests, secrets, errors, logs, deploy, rollback, plus auth, rate limits, backups or payments when those apply |
| Proof Review | Independently challenge evidence and identify missing proof |
| Agent Rules | Distill repeatable skills, reproduce failures and bound automation |
| Business Evidence | Validate customer problems, willingness to pay and measured results |
| Operator | Route tasks and prepare portable evidence checkpoints |

## Quickstart

See [QUICKSTART.md](QUICKSTART.md) for the five-minute path. Host install steps are in [INSTALL.md](INSTALL.md). After install, use [USAGE.md](USAGE.md).

1. Clone or download this repository.
2. Run `python3 scripts/self_check.py`.
3. In a coding assistant that can read local files, ask it to read `skills/prooflab-operator/SKILL.md` and assess one real task.
4. Record the proof in an evidence JSON file and run the checker. A reviewer should reproduce the underlying evidence, not only read the builder's summary.

No API key, account connection, hosted service, model download or background automation is required to read these workflows. The optional validator requires Python 3 and uses only the standard library.

## Run the examples locally

From repository root:

```sh
python3 skills/proof-plan/scripts/validate_proof.py examples/structure-ready.json
python3 skills/proof-plan/scripts/validate_proof.py examples/blocked.json
python3 skills/proof-plan/scripts/validate_proof.py examples/production-ready.json
python3 skills/proof-plan/scripts/validate_proof.py examples/production-blocked.json
python3 -m unittest discover -s skills/proof-plan/scripts -p 'test_*.py'
python3 scripts/verify_install.py
python3 scripts/self_check.py
python3 -m unittest discover -s examples/signup-app -p 'test_*.py'
```

`examples/structure-ready.json` and `examples/production-ready.json` exit 0, meaning their **structure** is ready for a review. `examples/blocked.json` exits 1 because a criterion has not been run and review is still pending. `examples/production-blocked.json` exits 1 because production gates were not run. All examples are fictional fixtures; none proves any real system works. The checker never validates evidence authenticity, reviewer independence or permission to act.

The worked prototype-to-production story is [examples/prototype-to-production.md](examples/prototype-to-production.md). Runnable fixtures are [examples/signup-app](examples/signup-app/README.md), [examples/checkout-app](examples/checkout-app/README.md) and [examples/backup-app](examples/backup-app/README.md). Dogfood reviews of the owner's other projects are in [examples/dogfood](examples/dogfood/razor.md), with matching checker records `razor.json` and `uchex.json`. Those records are blocked on purpose. Owner workflow notes are in [docs/WORKFLOW.md](docs/WORKFLOW.md). Passing those local tests still leaves production gates such as deploy and rollback unproven.

For a plain-English checker verdict:

```sh
python3 skills/proof-plan/scripts/validate_proof.py examples/production-blocked.json --format text
```

To score project claims against local traces, gate output, CI records, transcripts and articles:

```sh
python3 scripts/claim_board.py examples/claim-board/board.json --format text
```

A claim without evidence is UNPROVEN. See [docs/CLAIM_BOARD.md](docs/CLAIM_BOARD.md).

## Contributing

Start with one reproducible problem. Show a minimal failing case, a narrow change, the check that proves it, and remaining uncertainty. Read [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). Don't send private logs, prompts or credentials.

## Scope and limitations

This is ProofLab 0.7.2. On Windows, the symlink rejection test is skipped when the host cannot create a symlink. That skip is reported by the self-check and is not a blocked result. All examples are synthetic. The optional validator checks structure and internal consistency only. Workflow behavior can vary by model and host; the skills do not themselves enforce permissions, provide persistent memory, or guarantee correctness or profitability. Report only checks actually run. Host install layouts are documented; loading inside Codex, Cursor or Claude Code still needs the verification step on that host. GitHub repository description, topics and homepage are maintainer settings and are not changed by this tree.

How-to runbooks are in [docs/howto](docs/howto/README.md). Decision history is in [docs/DECISIONS.md](docs/DECISIONS.md).

See [CHANGELOG.md](CHANGELOG.md) for release notes.

Licensed under MIT. See [LICENSE](LICENSE), [NOTICE](NOTICE), and [COPYRIGHT](COPYRIGHT).
