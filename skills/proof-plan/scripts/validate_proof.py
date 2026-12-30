"""Validate evidence-record structure, not evidence truth or authorization."""
import json
import sys

PLACEHOLDERS = {"none", "n/a", "na", "tbd", "todo", "unknown", "not measured",
                "not run", "not-run", "pending", "-", "..."}


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def filled(value):
    """Non-empty and not an obvious placeholder."""
    return nonempty(value) and value.strip().casefold() not in PLACEHOLDERS


def identity(value):
    """Compare names ignoring case, spacing and punctuation."""
    return "".join(c for c in str(value).casefold() if c.isalnum())


def valid_identity(value):
    """Reject obvious placeholders, without claiming to authenticate a person."""
    return filled(value) and identity(value) not in {"", "unknownbuilder", "unknownreviewer", "notavailable", "unassigned"}


def validate(record):
    if not isinstance(record, dict):
        return ["record must be an object"]
    errors = []
    for key in ("objective", "environment", "version", "builder"):
        if not nonempty(record.get(key)):
            errors.append(f"missing {key}")
    if not valid_identity(record.get("builder")):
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
        for key in ("id", "expected"):
            if not nonempty(item.get(key)):
                errors.append(f"criterion {i}: missing {key}")
        for key in ("actual", "evidence"):
            if not filled(item.get(key)):
                errors.append(f"criterion {i}: missing or placeholder {key}")
        if nonempty(item.get("id")):
            ident = item["id"].strip().casefold()
            if ident in ids:
                errors.append(f"duplicate criterion {item['id'].strip()}")
            ids.add(ident)
        if item.get("status") != "pass":
            errors.append(f"criterion {i}: status must be exactly 'pass'")
    for flag in ("review_required", "irreversible"):
        if type(record.get(flag)) is not bool:
            errors.append(f"{flag} must be explicit boolean")
    irreversible = record.get("irreversible") is True
    review = record.get("review")
    if irreversible and record.get("review_required") is False:
        errors.append("irreversible work requires review")
    # A review may be omitted only if it is not required; any supplied
    # review must be an intact, distinct accepted review record.
    if record.get("review_required") is True or irreversible or "review" in record:
        if (not isinstance(review, dict)
                or not valid_identity(review.get("reviewer"))
                or identity(review.get("reviewer", "")) == identity(record.get("builder", ""))
                or review.get("status") != "accept"
                or not filled(review.get("evidence"))):
            errors.append("distinct accepted review record missing (status must be exactly 'accept')")
    if irreversible:
        approval = record.get("approval")
        if isinstance(approval, dict) and "status" not in approval:
            errors.append("legacy approval record: verify original approval before explicitly recording status 'approved'")
        if (not isinstance(approval, dict)
                or approval.get("status") != "approved"
                or not all(filled(approval.get(k)) for k in ("scope", "evidence"))):
            errors.append("approval needs status 'approved', scope and evidence")
    return errors


def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def main():
    record = None
    try:
        if len(sys.argv) != 2:
            raise ValueError("provide evidence.json")
        with open(sys.argv[1], "rb") as f:
            raw = f.read()
        encoding = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
        record = json.loads(raw.decode(encoding), object_pairs_hook=no_duplicate_keys)
        errors = validate(record)
    except RecursionError:
        errors = ["JSON is nested too deeply"]
    except (OSError, ValueError) as exc:
        errors = [str(exc)]
    print(json.dumps({
        "status": "blocked" if errors else "structure_ready_for_review",
        "review_skipped": isinstance(record, dict) and record.get("review_required") is False
                          and record.get("irreversible") is False
                          and "review" not in record,
        "errors": errors,
        "limitation": "Does not establish evidence authenticity, independence, authorization or outcome.",
    }, indent=2))
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
