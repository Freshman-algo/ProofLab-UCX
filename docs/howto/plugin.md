# Use the ProofLab plugin

ProofLab is a plugin of skills. The operator skill is `skills/prooflab-operator/SKILL.md`.

## First prompt

From `USAGE.md`:

> Read `skills/prooflab-operator/SKILL.md`. Use ProofLab on this task: [goal]. Say what is proven, what is not, and the smallest next check. Do not deploy, pay, publish or send anything.

## Skill routing

The operator skill routes work as follows:

- transcripts and claims: `research-intake`
- acceptance criteria and demonstrations: `proof-plan`
- prototype that must take real users: `production-readiness`
- fresh audit: `proof-review`
- recurring mistakes: `agent-rules`
- customers, costs, and results: `business-evidence`
- scored dashboard claims: `scripts/claim_board.py`

## Manifests

These files identify the plugin as `prooflab`:

- `plugin.json`
- `.codex-plugin/plugin.json`
- `.claude-plugin/plugin.json`
- `.cursor-plugin/plugin.json`

`scripts/verify_install.py` requires those manifests to share one version, and requires each skill `license` field to be `MIT`.

## Limits

The plugin does not execute trades, payments, deploys, or messages. A skill file is not an always-running agent. Host loading still needs the verification step in `INSTALL.md`.
