#!/usr/bin/env python3
# Copyright (c) 2026-2027 Uchenna Lesedi Manyaka (Uche Labs).
"""Verify ProofLab plugin packaging for documented hosts. Does not install anything."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL_NAMES = (
    "agent-rules",
    "business-evidence",
    "production-readiness",
    "proof-plan",
    "proof-review",
    "prooflab-operator",
    "research-intake",
)
MANIFESTS = (
    ROOT / "plugin.json",
    ROOT / ".codex-plugin" / "plugin.json",
    ROOT / ".claude-plugin" / "plugin.json",
    ROOT / ".cursor-plugin" / "plugin.json",
)


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def skill_frontmatter(skill_md):
    lines = skill_md.read_text(encoding="utf-8").splitlines()
    fields = {}
    if not lines or lines[0].strip() != "---":
        return fields
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip().strip('"')
    return fields


def check_skills(errors, expected_names):
    skills_dir = ROOT / "skills"
    found = []
    for skill_dir in sorted(path for path in skills_dir.iterdir() if path.is_dir()):
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"missing {skill_md.relative_to(ROOT)}")
            continue
        fields = skill_frontmatter(skill_md)
        name = fields.get("name")
        if name != skill_dir.name:
            errors.append(f"{skill_md.relative_to(ROOT)} name {name!r} does not match directory")
        description = fields.get("description", "")
        if not description or len(description) > 1024:
            errors.append(f"{skill_md.relative_to(ROOT)} description must be 1-1024 characters")
        if fields.get("license") != "MIT":
            errors.append(f"{skill_md.relative_to(ROOT)} license must be MIT")
        if not fields.get("compatibility"):
            errors.append(f"{skill_md.relative_to(ROOT)} missing compatibility")
        found.append(skill_dir.name)
    missing = [name for name in expected_names if name not in found]
    extra = [name for name in found if name not in expected_names]
    if missing:
        errors.append("missing skills: " + ", ".join(missing))
    if extra:
        errors.append("unexpected skills: " + ", ".join(extra))
    return found


def main():
    errors = []
    versions = {}
    for path in MANIFESTS:
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")
            continue
        try:
            data = load_json(path)
        except json.JSONDecodeError as exc:
            errors.append(f"{path.relative_to(ROOT)} is not valid JSON: {exc}")
            continue
        if data.get("name") != "prooflab":
            errors.append(f"{path.relative_to(ROOT)} name must be prooflab")
        version = data.get("version")
        if not version:
            errors.append(f"{path.relative_to(ROOT)} missing version")
        else:
            versions[str(path.relative_to(ROOT))] = version
    unique_versions = set(versions.values())
    if len(unique_versions) > 1:
        errors.append("manifest versions differ: " + json.dumps(versions, sort_keys=True))

    plugin = load_json(ROOT / "plugin.json") if (ROOT / "plugin.json").is_file() else {}
    if plugin.get("$schema") != "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json":
        errors.append("plugin.json must declare the Agent Plugins 1.0.0 schema")

    expected = list(SKILL_NAMES)
    if not (ROOT / "skills" / "production-readiness" / "SKILL.md").is_file():
        expected.remove("production-readiness")
    found = check_skills(errors, expected)

    mcp_json = ROOT / "mcp.json"
    mcp_status = "absent: ProofLab ships skills, not an MCP server"
    if mcp_json.is_file():
        mcp_status = "present"
        try:
            mcp = load_json(mcp_json)
        except json.JSONDecodeError as exc:
            errors.append(f"mcp.json is not valid JSON: {exc}")
            mcp = {}
        servers = mcp.get("mcpServers", {})
        if servers:
            errors.append("mcp.json must not declare servers; ProofLab is not an MCP server")
        text = mcp_json.read_text(encoding="utf-8").casefold()
        for needle in ("api_key", "secret", "token", "password"):
            if needle in text:
                errors.append(f"mcp.json contains {needle!r}")

    catalogs = (
        ROOT / ".agents" / "plugins" / "marketplace.json",
        ROOT / ".claude-plugin" / "marketplace.json",
        ROOT / ".cursor-plugin" / "marketplace.json",
    )
    for path in catalogs:
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")
            continue
        try:
            load_json(path)
        except json.JSONDecodeError as exc:
            errors.append(f"{path.relative_to(ROOT)} is not valid JSON: {exc}")

    report = {
        "status": "blocked" if errors else "install_layout_ready",
        "errors": errors,
        "skills": found,
        "versions": versions,
        "mcp": mcp_status,
        "hosts": {
            "codex": "root plugin.json and .codex-plugin/plugin.json",
            "cursor": "root plugin.json Agent Plugin layout and .cursor-plugin/plugin.json",
            "claude_code": ".claude-plugin/plugin.json",
            "mcp": "not applicable as a server; skills can still be read by an MCP-capable host",
        },
        "limitation": "Layout checks do not prove a host loaded the plugin. Follow INSTALL.md host verification steps.",
    }
    print(json.dumps(report, indent=2))
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
