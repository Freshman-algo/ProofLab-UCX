# ProofLab quickstart

Five minutes, no account required.

## 1. Check the checkout

```sh
python3 scripts/self_check.py
```

That command should exit 0. On Windows, a skipped symlink test is reported as skipped, not blocked.

## 2. Ask for a proof, not a demo

In a coding assistant that can read local files:

> Read `skills/prooflab-operator/SKILL.md`. Use ProofLab to assess this task: [goal]. Give the most important assumption, the smallest useful test, acceptance criteria, evidence and what remains unproven. Don't execute external actions.

A useful first probe:

> A developer says "the signup form is fixed, all tests pass". No one has submitted the form. What remains unproven?

The answer should say user-journey readiness is not proven.

## 3. If the prototype already demos

Read `skills/production-readiness/SKILL.md` and walk [examples/prototype-to-production.md](examples/prototype-to-production.md). Run the fixture app checks:

```sh
python3 -m unittest discover -s examples/signup-app -p 'test_*.py'
```

Then run:

```sh
python3 skills/proof-plan/scripts/validate_proof.py examples/production-blocked.json
python3 skills/proof-plan/scripts/validate_proof.py examples/production-ready.json
```

The first exits 1. The second exits 0 for structure only.

## 4. Install into a host

Follow [INSTALL.md](INSTALL.md) for Codex, Cursor, Claude Code, VS Code, or a file-reading assistant. Then read [USAGE.md](USAGE.md). ProofLab does not ship an MCP server. After install, repeat the signup-form question on that host.
