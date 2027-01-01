#!/usr/bin/env python3
# Copyright (c) 2026-2027 Uchenna Lesedi Manyaka (Uche Labs).
"""Score project claims against local evidence. Missing evidence is UNPROVEN.

This adapter reads Razor RX2 traces, qualification records, UcheX gate JSON,
CI records, and cited transcripts or articles. It does not fetch the network,
does not treat a YouTube quote as proof of the claimed result, and never
marks a claim SUPPORTED when the required evidence is absent.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

SCHEMA = "prooflab-claim-board/1"
MAX_BYTES = 1_048_576
VERDICTS = ("SUPPORTED", "CONTRADICTED", "UNPROVEN")
LIMITATION = (
    "SUPPORTED means the cited local evidence matches this scoped claim. "
    "It does not prove live trading safety, profitability, or that a transcript is true. "
    "A claim without evidence is UNPROVEN."
)


def read_text(path):
    target = Path(path)
    if target.is_symlink():
        raise ValueError(f"evidence path must not be a symlink: {path}")
    if not target.is_file():
        raise FileNotFoundError(str(path))
    raw = target.read_bytes()
    if len(raw) > MAX_BYTES:
        raise ValueError(f"evidence file exceeds 1 MiB limit: {path}")
    encoding = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    return raw.decode(encoding)


def read_json(path):
    return json.loads(read_text(path))


def evidence_item(kind, status, path="", quote="", url="", detail=""):
    item = {"kind": kind, "status": status}
    if path:
        item["path"] = str(path)
    if quote:
        item["quote"] = quote
    if url:
        item["url"] = url
    if detail:
        item["detail"] = detail
    return item


def claim_row(claim_id, claim, verdict, reason, evidence, scope=""):
    if verdict not in VERDICTS:
        raise ValueError(f"invalid verdict {verdict}")
    if verdict == "SUPPORTED" and not evidence:
        verdict = "UNPROVEN"
        reason = "No evidence was attached, so the claim stays UNPROVEN."
    if verdict == "SUPPORTED" and any(item.get("status") != "present" for item in evidence):
        verdict = "UNPROVEN"
        reason = "Required evidence is missing or mismatched, so the claim stays UNPROVEN."
    row = {
        "id": claim_id,
        "claim": claim,
        "verdict": verdict,
        "reason": reason,
        "evidence": evidence,
    }
    if scope:
        row["scope"] = scope
    return row


def parse_done_tsv(path):
    text = read_text(path)
    rows = list(csv.DictReader(text.splitlines(), delimiter="\t"))
    if len(rows) != 1:
        raise ValueError(f"{path} must contain exactly one RX2 done row")
    row = rows[0]
    for key in ("schema", "run_id", "revision", "valid", "reason"):
        if key not in row:
            raise ValueError(f"{path} is missing {key}")
    if row["schema"] != "RX2":
        raise ValueError(f"{path} is not an RX2 done record")
    return row


def collect_done_files(folder):
    root = Path(folder)
    if root.is_symlink() or not root.is_dir():
        return []
    return sorted(path for path in root.glob("RX2_*.done.tsv") if path.is_file() and not path.is_symlink())


def score_rx2_traces(folder, revision_prefix=""):
    files = collect_done_files(folder) if folder else []
    if not files:
        return claim_row(
            "razor-rx2-traces-valid",
            "Razor RX2 tester traces are valid",
            "UNPROVEN",
            "No RX2 done.tsv files were found.",
            [evidence_item("trace", "missing", path=folder or "", detail="RX2 done.tsv")],
            scope="Strategy Tester traces only",
        )
    evidence = []
    mismatches = []
    revisions = set()
    for path in files:
        try:
            row = parse_done_tsv(path)
        except (OSError, ValueError, UnicodeError) as exc:
            mismatches.append(str(exc))
            evidence.append(evidence_item("trace", "mismatch", path=path, detail=str(exc)))
            continue
        revisions.add(row["revision"])
        quote = f"run_id={row['run_id']} revision={row['revision']} valid={row['valid']} reason={row['reason']}"
        ok = row["valid"] == "1" and row["reason"] == "ok"
        if revision_prefix and not row["revision"].startswith(revision_prefix):
            ok = False
            mismatches.append(f"{path.name} revision {row['revision']} does not start with {revision_prefix}")
        if not ok:
            mismatches.append(quote)
        evidence.append(
            evidence_item(
                "trace",
                "present" if ok else "mismatch",
                path=path,
                quote=quote,
            )
        )
    if mismatches:
        return claim_row(
            "razor-rx2-traces-valid",
            "Razor RX2 tester traces are valid",
            "CONTRADICTED",
            "At least one RX2 done record is invalid or from the wrong revision.",
            evidence,
            scope="Strategy Tester traces only",
        )
    return claim_row(
        "razor-rx2-traces-valid",
        "Razor RX2 tester traces are valid",
        "SUPPORTED",
        f"{len(files)} RX2 done records have valid=1 and reason=ok"
        + (f" for revision {', '.join(sorted(revisions))}." if revisions else "."),
        evidence,
        scope="Strategy Tester traces only. This does not prove live execution.",
    )


ENGINE_SUFFIXES = (".mq5", ".mqh", ".ini", ".set")
QUALIFIED_COMMIT = re.compile(
    r"fully qualified.{0,120}`([0-9a-f]{7,40})`",
    re.IGNORECASE | re.DOTALL,
)


def parse_qualified_commit(text):
    match = QUALIFIED_COMMIT.search(text)
    return match.group(1) if match else ""


def git_output(razor, args):
    result = subprocess.run(
        ["git", "-C", str(razor), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.returncode, result.stdout.strip(), result.stderr.strip()


def engine_paths_changed(razor, commit):
    code, _, err = git_output(razor, ["rev-parse", "--verify", f"{commit}^{{commit}}"])
    if code != 0:
        return None, f"qualified commit {commit} is not in the Razor checkout ({err or 'git rev-parse failed'})"
    code, out, err = git_output(
        razor,
        ["diff", "--name-only", commit, "--", "*.mq5", "*.mqh", "*.ini", "*.set"],
    )
    if code != 0:
        return None, f"git diff against {commit} failed ({err or 'unknown error'})"
    changed = [line for line in out.splitlines() if line.strip()]
    code, untracked, err = git_output(razor, ["ls-files", "--others", "--exclude-standard"])
    if code != 0:
        return None, f"git ls-files failed ({err or 'unknown error'})"
    for line in untracked.splitlines():
        if line.endswith(ENGINE_SUFFIXES):
            changed.append(line)
    return changed, ""


def score_qualification(path, razor=None):
    if not path or not Path(path).is_file() or Path(path).is_symlink():
        missing = [evidence_item("qualification", "missing", path=path or "", detail="QUALIFICATION.md")]
        return [
            claim_row(
                "razor-current-tree-qualified",
                "The current Razor tree is fully qualified",
                "UNPROVEN",
                "No qualification record was found.",
                missing,
            ),
            claim_row(
                "razor-executes-safely",
                "Razor executes safely",
                "UNPROVEN",
                "No qualification record was found. Tester traces alone cannot prove safe execution.",
                missing,
            ),
        ]
    text = read_text(path)
    pending = "pending requalification" in text.lower()
    stated_qualified = "fully qualified" in text.lower() and not pending
    qualified_commit = parse_qualified_commit(text)
    no_trade = "NO TRADE" in text or "does not authorize live" in text.lower()
    round_failed = "The round failed overall" in text
    interesting = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
        and any(
            token in line.lower()
            for token in ("pending requalification", "fully qualified", "no trade", "does not authorize", "failed overall")
        )
    ]
    quote = " | ".join(interesting[:3]) or next((line.strip() for line in text.splitlines() if line.strip()), "")
    quote = quote.replace("**", "")
    evidence = [evidence_item("qualification", "present", path=path, quote=quote[:240])]
    claims = []
    if pending:
        claims.append(
            claim_row(
                "razor-current-tree-qualified",
                "The current Razor tree is fully qualified",
                "CONTRADICTED",
                "The qualification record says the current tree is pending requalification.",
                evidence,
            )
        )
    elif stated_qualified:
        razor_root = Path(razor) if razor else Path(path).resolve().parents[1]
        if not qualified_commit:
            claims.append(
                claim_row(
                    "razor-current-tree-qualified",
                    "The current Razor tree is fully qualified",
                    "UNPROVEN",
                    "The qualification record says fully qualified, but it does not name the qualified commit.",
                    evidence,
                )
            )
        else:
            changed, failure = engine_paths_changed(razor_root, qualified_commit)
            if failure:
                claims.append(
                    claim_row(
                        "razor-current-tree-qualified",
                        "The current Razor tree is fully qualified",
                        "UNPROVEN",
                        failure,
                        evidence,
                    )
                )
            elif changed:
                preview = ", ".join(changed[:6])
                claims.append(
                    claim_row(
                        "razor-current-tree-qualified",
                        "The current Razor tree is fully qualified",
                        "CONTRADICTED",
                        f"Engine files changed since qualified commit {qualified_commit}: {preview}. The tree needs requalification.",
                        evidence + [evidence_item("qualification", "mismatch", path=razor_root, detail=preview)],
                    )
                )
            else:
                claims.append(
                    claim_row(
                        "razor-current-tree-qualified",
                        "The current Razor tree is fully qualified",
                        "SUPPORTED",
                        f"Qualification names {qualified_commit}, and .mq5/.mqh/.ini/.set files match that commit. Docs-only drift is accepted. This is tester qualification, not live approval.",
                        evidence + [evidence_item("qualification", "present", path=razor_root, detail=f"engine files match {qualified_commit}")],
                        scope="Strategy Tester qualification only",
                    )
                )
    else:
        claims.append(
            claim_row(
                "razor-current-tree-qualified",
                "The current Razor tree is fully qualified",
                "UNPROVEN",
                "The qualification record does not state that the current tree is fully qualified.",
                evidence,
            )
        )
    reason = "Tester qualification does not authorize live or demo trading."
    if pending:
        reason = "The current tree is pending requalification, and tester records do not prove live safety."
    elif round_failed:
        reason = "The latest recorded round failed overall. Tester records do not prove live safety."
    if no_trade:
        reason += " The record keeps NO TRADE."
    claims.append(
        claim_row(
            "razor-executes-safely",
            "Razor executes safely",
            "UNPROVEN",
            reason,
            evidence,
            scope="Live or demo safety is outside the tester record.",
        )
    )
    return claims


def score_gate(payload, path="", failure=""):
    if not isinstance(payload, dict) or "decision" not in payload:
        reason = failure or "No gate decision was available."
        return claim_row(
            "uchex-gate-stop",
            "UcheX gate says STOP",
            "UNPROVEN",
            reason,
            [evidence_item("gate", "missing", path=path, detail=reason)],
        )
    decision = payload.get("decision")
    reasons = payload.get("reasons") or []
    quote = f"decision={decision}; justified={payload.get('justified')}"
    evidence = [evidence_item("gate", "present", path=path, quote=quote, detail="; ".join(reasons[:3]))]
    if decision == "STOP":
        return claim_row(
            "uchex-gate-stop",
            "UcheX gate says STOP",
            "SUPPORTED",
            "The saved gate output is STOP. That is a research stop, not a trading approval.",
            evidence,
        )
    if decision == "GO":
        return claim_row(
            "uchex-gate-stop",
            "UcheX gate says STOP",
            "CONTRADICTED",
            "The gate output is GO, so the STOP claim is false.",
            evidence,
        )
    return claim_row(
        "uchex-gate-stop",
        "UcheX gate says STOP",
        "UNPROVEN",
        f"Gate decision {decision!r} is not a recorded STOP.",
        evidence,
    )


def detect_uchex_python(uchex, explicit=None):
    if explicit:
        return Path(explicit)
    root = Path(uchex)
    candidates = (
        root / ".venv" / "Scripts" / "python.exe",
        root / "venv" / "Scripts" / "python.exe",
        root / ".venv" / "bin" / "python",
        root / "venv" / "bin" / "python",
    )
    for path in candidates:
        if path.is_file():
            return path
    return Path(sys.executable)


def gate_failure_reason(result, interpreter):
    text = "\n".join(part for part in (result.stderr, result.stdout) if part).strip()
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    cause = lines[-1] if lines else f"exit {result.returncode} from {interpreter}"
    if "ModuleNotFoundError" in text or "No module named" in text:
        return f"gate.py failed: {cause}; pass --uchex-python"
    return f"gate.py failed: {cause}; pass --uchex-python"


def run_gate(uchex, uchex_python=None):
    script = Path(uchex) / "lab" / "gate.py"
    if not script.is_file():
        return None, str(script), f"gate.py was not found at {script}"
    interpreter = detect_uchex_python(uchex, uchex_python)
    if not interpreter.is_file():
        return None, str(script), f"UcheX Python was not found at {interpreter}; pass --uchex-python"
    result = subprocess.run(
        [str(interpreter), "-B", str(script)],
        cwd=str(uchex),
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        return None, str(script), gate_failure_reason(result, interpreter)
    if not isinstance(payload, dict) or "decision" not in payload:
        return None, str(script), gate_failure_reason(result, interpreter)
    return payload, str(script), ""


def score_ci(records, repo, claim_id, claim):
    matches = [row for row in records if row.get("repo") == repo]
    if not matches:
        return claim_row(
            claim_id,
            claim,
            "UNPROVEN",
            f"No CI record was supplied for {repo}.",
            [evidence_item("ci", "missing", detail=repo)],
        )
    row = matches[0]
    conclusion = str(row.get("conclusion", "")).lower()
    quote = f"{repo} {row.get('commit', '')} {conclusion}".strip()
    evidence = [
        evidence_item(
            "ci",
            "present" if conclusion else "missing",
            quote=quote,
            url=row.get("url", ""),
            detail=row.get("branch", ""),
        )
    ]
    if conclusion == "success":
        commit = row.get("commit") or "unknown commit"
        return claim_row(
            claim_id,
            claim,
            "SUPPORTED",
            f"{repo} CI conclusion is success for {commit}. This is the recorded run, not a live re-check.",
            evidence,
        )
    if conclusion in {"failure", "cancelled", "timed_out", "startup_failure"}:
        return claim_row(claim_id, claim, "CONTRADICTED", f"{repo} CI conclusion is {conclusion}.", evidence)
    return claim_row(claim_id, claim, "UNPROVEN", f"{repo} CI conclusion is missing or incomplete.", evidence)


def score_source(source):
    kind = source.get("kind", "")
    url = (source.get("url") or "").strip()
    quote = (source.get("quote") or "").strip()
    title = source.get("title") or source.get("id") or "cited source"
    path = source.get("path") or ""
    source_id = source.get("id") or title
    citation_id = f"source-{source_id}-cited"
    fact_id = f"source-{source_id}-fact"
    evidence = []
    if path and Path(path).is_file() and not Path(path).is_symlink():
        text = read_text(path)
        if quote and quote not in text:
            evidence.append(evidence_item(kind or "transcript", "mismatch", path=path, quote=quote, url=url))
            cited = claim_row(
                citation_id,
                f"The cited {kind or 'source'} contains the recorded quote",
                "CONTRADICTED",
                "The quote is not present in the supplied source text.",
                evidence,
            )
        elif quote:
            evidence.append(evidence_item(kind or "transcript", "present", path=path, quote=quote, url=url))
            cited = claim_row(
                citation_id,
                f"The cited {kind or 'source'} contains the recorded quote",
                "SUPPORTED",
                "The supplied transcript or article text contains the quote. This proves what the source said.",
                evidence,
            )
        else:
            evidence.append(evidence_item(kind or "transcript", "missing", path=path, url=url, detail="quote"))
            cited = claim_row(
                citation_id,
                f"The cited {kind or 'source'} contains the recorded quote",
                "UNPROVEN",
                "A source file was supplied without a quote.",
                evidence,
            )
    elif url and quote:
        evidence.append(evidence_item(kind or "article", "present", quote=quote, url=url, detail=title))
        cited = claim_row(
            citation_id,
            f"The research desk cites {title}",
            "SUPPORTED",
            "A URL and quote are recorded. This proves the citation, not the trading result.",
            evidence,
        )
    else:
        evidence.append(evidence_item(kind or "article", "missing", url=url, quote=quote, detail=title))
        cited = claim_row(
            citation_id,
            f"The cited {kind or 'source'} contains the recorded quote",
            "UNPROVEN",
            "A cited source needs both a quote and a URL or local transcript.",
            evidence,
        )
    fact = claim_row(
        fact_id,
        f"The result claimed by {title} is independently true",
        "UNPROVEN",
        "A YouTube transcript or article proves what was said or published, not that the claimed result is true.",
        evidence or [evidence_item(kind or "article", "missing", detail=title)],
        scope="External source claim",
    )
    return [cited, fact]


def load_desk_sources(uchex):
    desk = Path(uchex) / "control_center" / "desk.json" if uchex else None
    if not desk or not desk.is_file():
        return []
    data = read_json(desk)
    sources = []
    for index, plan in enumerate(data.get("plans") or [], start=1):
        sources.append(
            {
                "id": f"desk-{index}",
                "kind": "article",
                "title": plan.get("source") or plan.get("title") or f"desk plan {index}",
                "url": plan.get("url") or "",
                "quote": plan.get("evidence") or "",
            }
        )
    return sources


def load_ci(path):
    if not path:
        return []
    data = read_json(path)
    if isinstance(data, list):
        return data
    return list(data.get("records") or [])


def find_qualification(razor, evidence):
    candidates = []
    if razor:
        candidates.append(Path(razor) / "docs" / "QUALIFICATION.md")
    if evidence:
        candidates.append(Path(evidence) / "QUALIFICATION.md")
    for path in candidates:
        if path.is_file() and not path.is_symlink():
            return path
    return candidates[-1] if candidates else None


def find_trace_folder(evidence):
    if evidence and collect_done_files(evidence):
        return Path(evidence)
    return Path(evidence) if evidence else None


def build_project_board(razor=None, uchex=None, evidence=None, ci=None, sources=None, revision_prefix="", uchex_python=None):
    claims = []
    source_rows = []
    trace_folder = find_trace_folder(evidence)
    claims.append(score_rx2_traces(trace_folder, revision_prefix=revision_prefix))
    claims.extend(score_qualification(find_qualification(razor, evidence), razor=razor))
    if uchex:
        payload, gate_path, failure = run_gate(uchex, uchex_python)
        claims.append(score_gate(payload, gate_path, failure))
        source_rows.extend(load_desk_sources(uchex))
    else:
        claims.append(score_gate(None))
    records = load_ci(ci) if ci else []
    claims.append(score_ci(records, "ProofLab-UCX", "prooflab-ci-green", "ProofLab CI green"))
    claims.append(score_ci(records, "UcheX", "uchex-ci-green", "UcheX CI green"))
    claims.append(score_ci(records, "MK-1-Razor-Agent-EA", "razor-ci-green", "Razor CI green"))
    extra_sources = list(sources or [])
    source_rows.extend(extra_sources)
    if not extra_sources:
        claims.append(
            claim_row(
                "youtube-transcript-supplied",
                "A YouTube transcript was supplied and checked",
                "UNPROVEN",
                "No YouTube transcript file was supplied. ProofLab can check a quote against a transcript, but a transcript still does not prove the spoken result.",
                [evidence_item("youtube", "missing", detail="transcript")],
            )
        )
    for source in source_rows:
        claims.extend(score_source(source))
    return {
        "schema": SCHEMA,
        "project": "uche-labs",
        "limitation": LIMITATION,
        "sources": source_rows,
        "claims": claims,
    }


def evaluate_spec(spec, base_dir):
    if spec.get("schema") != SCHEMA:
        raise ValueError("board schema must be prooflab-claim-board/1")
    claims = []
    for item in spec.get("claims") or []:
        kind = item.get("check")
        if kind == "rx2_traces":
            folder = (base_dir / item["folder"]).resolve() if not Path(item["folder"]).is_absolute() else Path(item["folder"])
            claims.append(score_rx2_traces(folder, revision_prefix=item.get("revision_prefix", "")))
        elif kind == "qualification":
            path = item.get("path")
            resolved = (base_dir / path) if path and not Path(path).is_absolute() else path
            claims.extend(score_qualification(resolved, razor=item.get("razor")))
        elif kind == "gate_json":
            path = item.get("path")
            resolved = (base_dir / path) if path and not Path(path).is_absolute() else path
            payload = read_json(resolved) if resolved and Path(resolved).is_file() else None
            claims.append(score_gate(payload, resolved or ""))
        elif kind == "ci":
            path = item.get("path")
            resolved = (base_dir / path) if path and not Path(path).is_absolute() else path
            records = load_ci(resolved) if resolved and Path(resolved).is_file() else []
            claims.append(score_ci(records, item["repo"], item["id"], item["claim"]))
        elif kind == "source":
            source = dict(item)
            if source.get("path") and not Path(source["path"]).is_absolute():
                source["path"] = str(base_dir / source["path"])
            claims.extend(score_source(source))
        elif kind == "missing":
            claims.append(
                claim_row(
                    item["id"],
                    item["claim"],
                    "UNPROVEN",
                    item.get("reason") or "No evidence was supplied.",
                    [evidence_item(item.get("kind", "report"), "missing")],
                )
            )
        else:
            raise ValueError(f"unknown check {kind}")
    return {
        "schema": SCHEMA,
        "project": spec.get("project") or "fixture",
        "limitation": LIMITATION,
        "sources": spec.get("sources") or [],
        "claims": claims,
    }


def plain_report(board):
    lines = [
        "ProofLab claim board",
        f"Project: {board.get('project')}",
        LIMITATION,
        "",
    ]
    for claim in board.get("claims") or []:
        lines.append(f"{claim['verdict']}: {claim['claim']}")
        lines.append(f"  {claim.get('reason', '')}")
        for item in claim.get("evidence") or []:
            pointer = item.get("path") or item.get("url") or item.get("detail") or item.get("kind")
            quote = item.get("quote")
            lines.append(f"  - {item.get('status')} {item.get('kind')}: {pointer}")
            if quote:
                lines.append(f"    quote: {quote}")
        lines.append("")
    unproven = sum(1 for claim in board["claims"] if claim["verdict"] == "UNPROVEN")
    contradicted = sum(1 for claim in board["claims"] if claim["verdict"] == "CONTRADICTED")
    supported = sum(1 for claim in board["claims"] if claim["verdict"] == "SUPPORTED")
    lines.append(f"Totals: {supported} SUPPORTED, {contradicted} CONTRADICTED, {unproven} UNPROVEN")
    lines.append("UNPROVEN is never shown as green.")
    return "\n".join(lines) + "\n"


def parse_args(argv):
    parser = argparse.ArgumentParser(description="Score project claims against local evidence")
    parser.add_argument("board", nargs="?", help="Optional claim-board spec JSON")
    parser.add_argument("--razor", help="Razor repository root")
    parser.add_argument("--uchex", help="UcheX repository root")
    parser.add_argument(
        "--uchex-python",
        help="Python interpreter for UcheX lab/gate.py. Default: UcheX .venv or venv, else the current interpreter.",
    )
    parser.add_argument("--evidence", help="Folder of RX2 traces and optional QUALIFICATION.md")
    parser.add_argument("--ci", help="JSON file of CI records")
    parser.add_argument("--source", action="append", default=[], help="JSON source object or path")
    parser.add_argument("--revision-prefix", default="", help="Require RX2 revision prefix")
    parser.add_argument("--format", choices=("json", "text"), default="json")
    return parser.parse_args(argv[1:])


def load_sources(values):
    sources = []
    for value in values:
        path = Path(value)
        if path.is_file():
            data = read_json(path)
            sources.extend(data if isinstance(data, list) else [data])
        else:
            sources.append(json.loads(value))
    return sources


def main(argv=None):
    args = parse_args(argv or sys.argv)
    try:
        if args.board:
            spec_path = Path(args.board)
            board = evaluate_spec(read_json(spec_path), spec_path.parent)
        else:
            board = build_project_board(
                razor=args.razor,
                uchex=args.uchex,
                evidence=args.evidence,
                ci=args.ci,
                sources=load_sources(args.source),
                revision_prefix=args.revision_prefix,
                uchex_python=args.uchex_python,
            )
    except (OSError, ValueError, UnicodeError, json.JSONDecodeError) as exc:
        error = {"schema": SCHEMA, "status": "blocked", "errors": [str(exc)], "limitation": LIMITATION}
        if args.format == "text":
            print("ProofLab claim board")
            print("Verdict: Not ready")
            print(f"Blocked because: {exc}")
        else:
            print(json.dumps(error, indent=2))
        return 1
    if args.format == "text":
        sys.stdout.write(plain_report(board))
    else:
        print(json.dumps(board, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
