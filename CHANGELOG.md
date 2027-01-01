# Changelog

## 0.4.0 - 2027-01-01

Hardening and packaging release after the v0.2.0 public framework. This version is not a GitHub Release and is not listed on a plugin marketplace.

### Checker
- Reject a `pass` criterion whose `actual` does not match `expected`.
- Reject duplicate JSON keys instead of keeping the last value.
- Require review and `approval.status` `approved` for irreversible work.
- Reject placeholder evidence, identities and production-gate checks.
- Normalize criterion IDs and reviewer/builder identity comparison.
- Return JSON on CLI failures, including deeply nested JSON.

### Install
- Document Codex, Cursor, Claude Code, file-reading and MCP verification paths in `INSTALL.md`.
- Add Claude Code and Cursor manifests plus local catalog files.
- Add `scripts/verify_install.py`. ProofLab still ships no MCP server.

### Production path
- Add the `production-readiness` skill and checklist.
- Add checker rules for tests, secrets, error handling, logging, deploy and rollback.
- Add a synthetic signup-form walkthrough and production fixtures.

### Docs and repo
- Add `QUICKSTART.md`, this changelog, `SECURITY.md` and CI for the documented checks.
- README commands use `python3`.

## 0.2.0 - 2026-12-30

Initial public framework: six skills, structure-only checker, Codex/Agent Plugins manifests.
