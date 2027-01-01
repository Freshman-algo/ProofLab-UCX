# Copyright (c) 2026-2027 Uchenna Lesedi Manyaka (Uche Labs).
"""Validate evidence-record structure, not evidence truth or authorization."""
import json
import sys
from pathlib import Path

MAX_BYTES = 1_048_576
PLACEHOLDERS = {
    "none",
    "n/a",
    "na",
    "tbd",
    "todo",
    "unknown",
    "not measured",
    "not run",
    "not-run",
    "pending",
    "-",
    "...",
}
PLACEHOLDER_IDENTITIES = {
    "",
    "unknownbuilder",
    "unknownreviewer",
    "notavailable",
    "unassigned",
}
PRODUCTION_GATES = (
    "tests",
    "secrets",
    "error_handling",
    "logging",
    "deploy",
    "rollback",
)
SCOPE_GATES = {
    "accounts": "auth",
    "public_endpoint": "rate_limits",
    "persistent_data": "backups",
    "payments": "payments_safety",
}
ALLOWED_GATES = PRODUCTION_GATES + tuple(SCOPE_GATES.values())


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def filled(value):
    """Non-empty and not an obvious placeholder."""
    return nonempty(value) and value.strip().casefold() not in PLACEHOLDERS


def identity(value):
    """Compare names ignoring case, spacing, punctuation and format characters."""
    return "".join(c for c in str(value).casefold() if c.isalnum())


def valid_identity(value):
    """Reject obvious placeholders, without claiming to authenticate a person."""
    return filled(value) and identity(value) not in PLACEHOLDER_IDENTITIES


def criterion_label(item, index):
    ident = item.get("id")
    if nonempty(ident):
        return ident.strip()
    return str(index)


def validate(record):
    if not isinstance(record, dict):
        return ["record must be an object"]
    errors = []
    for key in ("objective", "environment", "version", "builder"):
        if not nonempty(record.get(key)):
            errors.append(f"missing {key}")
    if nonempty(record.get("builder")) and not valid_identity(record.get("builder")):
        errors.append("builder must be a non-placeholder identity")
    criteria = record.get("criteria")
    if not isinstance(criteria, list) or not criteria:
        errors.append("no acceptance criteria")
        criteria = []
    ids = set()
    for i, item in enumerate(criteria):
        if not isinstance(item, dict):
            errors.append(f"criterion {i}: not an object")
            continue
        label = criterion_label(item, i)
        ident = item.get("id")
        if not nonempty(ident):
            errors.append(f"criterion {i}: missing id")
        if not nonempty(item.get("expected")):
            errors.append(f"criterion {label}: missing expected")
        status = item.get("status")
        if status == "pass":
            if not filled(item.get("actual")):
                errors.append(f"criterion {label}: missing or placeholder actual")
            elif nonempty(item.get("expected")) and item.get("actual").strip() != item.get("expected").strip():
                errors.append(
                    f"criterion {label}: actual does not match expected "
                    f"(expected {item.get('expected').strip()!r}, actual {item.get('actual').strip()!r})"
                )
            if not filled(item.get("evidence")):
                errors.append(f"criterion {label}: missing or placeholder evidence")
        else:
            if not nonempty(item.get("actual")):
                errors.append(f"criterion {label}: missing actual")
            if not nonempty(item.get("evidence")):
                errors.append(f"criterion {label}: missing evidence")
            errors.append(status_error(f"criterion {label}", status, "pass"))
        if nonempty(ident):
            normalized = ident.strip().casefold()
            if normalized in ids:
                errors.append(f"duplicate criterion {ident.strip()}")
            ids.add(normalized)
    for flag in ("review_required", "irreversible"):
        if type(record.get(flag)) is not bool:
            errors.append(f"{flag} must be explicit boolean")
    irreversible = record.get("irreversible") is True
    review_required = record.get("review_required") is True
    if irreversible and record.get("review_required") is False:
        errors.append("irreversible work requires review")
    review = record.get("review")
    if review_required or irreversible or "review" in record:
        if (
            not isinstance(review, dict)
            or not valid_identity(review.get("reviewer"))
            or identity(review.get("reviewer", "")) == identity(record.get("builder", ""))
            or review.get("status") != "accept"
            or not filled(review.get("evidence"))
        ):
            detail = ""
            if isinstance(review, dict):
                detail = "; " + status_error("review", review.get("status"), "accept")
            errors.append("distinct accepted review record missing" + detail)
    if irreversible:
        approval = record.get("approval")
        if (
            not isinstance(approval, dict)
            or approval.get("status") != "approved"
            or not filled(approval.get("scope"))
            or not filled(approval.get("evidence"))
        ):
            detail = ""
            if isinstance(approval, dict):
                detail = "; " + status_error("approval", approval.get("status"), "approved")
            errors.append("approval needs status 'approved', scope and evidence" + detail)
    errors.extend(validate_production(record))
    return errors


def validate_production(record):
    """Require production gates only when the record asks for a production path."""
    errors = []
    flag = record.get("production_required")
    production = record.get("production")
    if flag is None and production is None:
        return errors
    if flag is not None and type(flag) is not bool:
        errors.append("production_required must be explicit boolean")
        return errors
    if flag is False and production is None:
        return errors
    if flag is not True and production is not None:
        errors.append("production gates require production_required true")
    if flag is True and record.get("review_required") is not True:
        errors.append("production readiness requires review")
    required = list(PRODUCTION_GATES)
    if flag is True:
        scope = record.get("scope")
        if not isinstance(scope, dict):
            errors.append(
                "production readiness requires scope.accounts, scope.public_endpoint, "
                "scope.persistent_data and scope.payments as explicit booleans"
            )
        else:
            for key, gate in SCOPE_GATES.items():
                if type(scope.get(key)) is not bool:
                    errors.append(f"scope.{key} must be explicit boolean")
                elif scope.get(key) is True:
                    required.append(gate)
    if not isinstance(production, dict):
        errors.append("production readiness gates missing")
        return errors
    for gate in required:
        errors.extend(validate_gate(production, gate))
    for gate in ALLOWED_GATES:
        if gate not in required and gate in production:
            errors.extend(validate_gate(production, gate))
    extra = sorted(set(production) - set(ALLOWED_GATES))
    if extra:
        errors.append("unknown production gates: " + ", ".join(extra))
    return errors


def validate_gate(production, gate):
    errors = []
    item = production.get(gate)
    if not isinstance(item, dict):
        errors.append(f"production gate {gate}: missing")
        return errors
    if item.get("status") != "pass":
        errors.append(status_error(f"production gate {gate}", item.get("status"), "pass"))
    if not filled(item.get("evidence")):
        errors.append(f"production gate {gate}: missing or placeholder evidence")
    if not filled(item.get("check")):
        errors.append(f"production gate {gate}: missing or placeholder check")
    return errors


def status_error(label, value, expected):
    if value is None:
        return f"{label}: status missing; must be exactly {expected!r}"
    if isinstance(value, str) and value.casefold() == expected and value != expected:
        return (
            f"{label}: status must be exactly {expected!r} "
            f"(got {value!r}; status is case-sensitive)"
        )
    return f"{label}: status must be exactly {expected!r} (got {value!r})"


def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load_record(path):
    target = Path(path)
    if target.is_symlink():
        raise ValueError("evidence path must not be a symlink")
    if target.is_dir():
        raise ValueError(f"evidence path is a directory: {path}")
    if not target.is_file():
        raise ValueError(f"evidence file not found: {path}")
    with target.open("rb") as handle:
        raw = handle.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("evidence file exceeds 1 MiB limit")
    encoding = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    try:
        text = raw.decode(encoding)
    except UnicodeError as exc:
        raise ValueError(
            "evidence file is not valid UTF-8 or UTF-16 JSON; "
            f"save the record as UTF-8 ({exc})"
        ) from exc
    try:
        return json.loads(text, object_pairs_hook=no_duplicate_keys)
    except json.JSONDecodeError as exc:
        raise ValueError(f"evidence file is not valid JSON: {exc}") from exc


def plain_report(errors, record=None):
    lines = ["ProofLab report"]
    if isinstance(record, dict) and nonempty(record.get("objective")):
        lines.append(f"Objective: {record.get('objective').strip()}")
    if errors:
        lines.append("Verdict: Not ready for review")
        lines.append("Blocked because:")
        lines.extend(f"- {error}" for error in errors)
        lines.append("Next: fix the first blocker, then run the checker again.")
    else:
        lines.append("Verdict: Structure is ready for review")
        lines.append("This does not prove the evidence is true or that the app is safe to ship.")
    lines.append("Limitation: Does not establish evidence authenticity, independence, authorization or outcome.")
    return "\n".join(lines)


def result_payload(errors, record=None):
    review_skipped = (
        isinstance(record, dict)
        and record.get("review_required") is False
        and record.get("irreversible") is False
        and "review" not in record
    )
    return {
        "status": "blocked" if errors else "structure_ready_for_review",
        "review_skipped": review_skipped,
        "errors": errors,
        "limitation": "Does not establish evidence authenticity, independence, authorization or outcome.",
    }


def parse_args(argv):
    fmt = "json"
    path = None
    args = list(argv[1:])
    while args:
        item = args.pop(0)
        if item in ("--format", "-f"):
            if not args:
                raise ValueError("provide --format json or --format text")
            fmt = args.pop(0)
        elif item.startswith("-"):
            raise ValueError(f"unknown option {item}")
        elif path is None:
            path = item
        else:
            raise ValueError("provide exactly one evidence.json path")
    if path is None:
        raise ValueError("provide exactly one evidence.json path")
    if fmt not in ("json", "text"):
        raise ValueError("format must be json or text")
    return path, fmt


def main():
    record = None
    fmt = "json"
    try:
        path, fmt = parse_args(sys.argv)
        record = load_record(path)
        errors = validate(record)
    except RecursionError:
        errors = ["JSON is nested too deeply"]
    except (OSError, ValueError, UnicodeError) as exc:
        errors = [str(exc)]
    if fmt == "text":
        print(plain_report(errors, record))
    else:
        print(json.dumps(result_payload(errors, record), indent=2))
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
