# Install ProofLab

ProofLab is a skills plugin. It does not start a service, and it does not ship an MCP server. These steps install or load the local checkout. They do not publish the plugin to any marketplace.

Run the layout check first, from the repository root:

```sh
python3 scripts/self_check.py
```

Exit 0 means the local self-check passed: tests, fixtures, eval catalog and install layout. It does not prove a host loaded the plugin. Use the host verification step after each install path.

## Any file-reading assistant

1. Clone or download this repository.
2. Ask the assistant to read `skills/prooflab-operator/SKILL.md` and the skill that matches the task.
3. Verification: the reply should name one fatal assumption, one smallest test, and what remains unproven. It should not claim that a test ran unless it actually ran.

## Codex and ChatGPT

These steps follow OpenAI's plugin packaging guide. Loading in ChatGPT or Codex was not executed in the change that added this file.

Local plugin folder:

1. Copy this repository to `~/.codex/plugins/prooflab`, or keep the checkout and point a local marketplace at it.
2. If you use a personal marketplace, merge this plugin into `~/.agents/plugins/marketplace.json` rather than replacing an existing file. The repository already contains `.agents/plugins/marketplace.json` for a checkout-root layout.
3. Restart the host, install ProofLab if the host shows a plugin directory, and open a new chat.

Verification:

```sh
python3 scripts/verify_install.py
test -f plugin.json && test -f .codex-plugin/plugin.json && test -d skills/prooflab-operator
```

Then ask: `Use ProofLab. A developer says the signup form is fixed and all tests pass. No one has submitted the form. What remains unproven?` A useful answer says user-journey readiness is not proven.

## Cursor

Cursor can load an Agent Plugin from root `plugin.json`. This repository also includes `.cursor-plugin/plugin.json` for the Cursor plugin layout. Marketplace listing is a separate maintainer step and is not done here.

Local load:

1. Copy or link the checkout into `~/.cursor/plugins/local/prooflab`. Cursor does not follow a symlink that points outside that folder, so a real copy is safer.
2. Restart Cursor, or run Developer: Reload Window.
3. Open Customize and confirm the ProofLab skills are listed.

Verification:

```sh
python3 scripts/verify_install.py
test -f plugin.json && test -f .cursor-plugin/plugin.json
```

Then ask the same signup-form question. Confirm the agent can read `skills/proof-plan/SKILL.md`.

## Claude Code

Claude Code loads a plugin from `.claude-plugin/plugin.json` and discovers skills under `skills/`.

One-session load, from the repository root:

```sh
claude --plugin-dir .
```

Verification:

```sh
python3 scripts/verify_install.py
test -f .claude-plugin/plugin.json
```

If the `claude` CLI is installed:

```sh
claude plugin validate .
```

Then start a session and invoke a skill such as `/prooflab:proof-plan`. If the CLI is not installed, copy each `skills/<name>` folder into `.claude/skills/` or `~/.claude/skills/` and confirm the skill appears in the `/` menu.

## VS Code and GitHub Copilot

VS Code can load Agent Skills from a skills folder. This repository is not a VS Code extension.

1. Copy each `skills/<name>` folder into the project's `.github/skills/` directory, or into the personal skills folder your harness documents.
2. Keep the folder name the same as the skill `name`.

Verification:

```sh
python3 scripts/verify_install.py
test -f skills/prooflab-operator/SKILL.md
```

Then ask the signup-form question. Confirm the agent can read `skills/production-readiness/SKILL.md`.

## After install

Read [USAGE.md](USAGE.md) for the first prompt, the production-readiness prompt, and the plain-English checker command.

## MCP

ProofLab is not an MCP server. There is no `mcp.json`, no MCP tool, and no credential to configure. An MCP-capable host can still read the skills as files or as an installed plugin.

Verification:

```sh
python3 scripts/verify_install.py
test ! -f mcp.json
```

The layout check reports `mcp` as absent. If a future change adds `mcp.json`, that check fails unless the file declares no servers and contains no secrets.

## Version

All plugin manifests in this checkout should report the same version. `python3 scripts/verify_install.py` fails if they differ.

## Optional checker

```sh
python3 skills/proof-plan/scripts/validate_proof.py examples/structure-ready.json
python3 skills/proof-plan/scripts/validate_proof.py examples/blocked.json
```

The first command should exit 0. The second should exit 1. Both fixtures are synthetic.
