# Install ProofLab

These steps come from `INSTALL.md`, `scripts/verify_install.py`, and `scripts/self_check.py`.

ProofLab is a skills plugin. It does not start a service and it does not ship an MCP server.

## Check the checkout

From the repository root:

```sh
python3 scripts/self_check.py
python3 scripts/verify_install.py
```

On Windows use `python` if `python3` is not on PATH. CI does that in the `windows-latest` job.

`self_check.py` exits 0 only when every required check passes. A skipped host-limited test is reported as `skipped`, not as blocked.

`verify_install.py` checks plugin manifests, skill frontmatter, and that no MCP servers are declared. It does not prove a host loaded the plugin.

## Host paths

`INSTALL.md` documents these load paths:

- any file-reading assistant: read `skills/prooflab-operator/SKILL.md`
- Codex: root `plugin.json` and `.codex-plugin/plugin.json`
- Cursor: root `plugin.json` and `.cursor-plugin/plugin.json`
- Claude Code: `.claude-plugin/plugin.json`, or `claude --plugin-dir .`
- VS Code / Copilot: copy each `skills/<name>` folder into the host skills directory

After a host load, `INSTALL.md` asks for a signup-form question. A useful answer says user-journey readiness is not proven when the form was never submitted.

## What install does not prove

Layout checks do not prove Codex, Cursor, Claude Code, or VS Code loaded the skills. Host verification still has to be done on that host.
