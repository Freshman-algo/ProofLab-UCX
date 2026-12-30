"""Validate evidence-record structure, not evidence truth or authorization."""
import json
import sys
def nonempty(value):
    return isinstance(value, str) and bool(value.strip())
def validate(record):
    if not isinstance(record, dict):
        return ["record must be an object"]
    errors = []
    for key in ("objective", "environment", "version", "builder"):
        if not nonempty(record.get(key)):
            errors.append(f"missing {key}")
    criteria = record.get("criteria")
    if not isinstance(criteria, list) or not criteria:
        errors.append("no acceptance criteria")
        criteria = []
    ids = set()
    for i, item in enumerate(criteria):
        if not isinstance(item, dict):
            errors.append(f"criterion {i}: not an object")
            continue
        ident = item.get("id")
        for key in ("id", "expected", "actual", "evidence"):
            if not nonempty(item.get(key)):
                errors.append(f"criterion {i}: missing {key}")
        if nonempty(ident):
            if ident in ids: errors.append(f"duplicate criterion {ident}")
            ids.add(ident)
        if item.get("status") != "pass":
            errors.append(f"criterion {i}: not passed")
    for flag in ("review_required", "irreversible"):
        if type(record.get(flag)) is not bool:
            errors.append(f"{flag} must be explicit boolean")
    if record.get("review_required") is True:
        review = record.get("review")
        if (not isinstance(review, dict) or not nonempty(review.get("reviewer"))
            or review.get("reviewer", "").strip().casefold() == str(record.get("builder", "")).strip().casefold()
            or review.get("status") != "accept" or not nonempty(review.get("evidence"))):
            errors.append("distinct accepted review record missing")
    if record.get("irreversible") is True:
        approval = record.get("approval")
        if not isinstance(approval, dict) or not all(nonempty(approval.get(k)) for k in ("scope","evidence")):
            errors.append("approval scope/evidence record missing")
    return errors

def main():
    try:
        if len(sys.argv) != 2: raise ValueError("provide evidence.json")
        with open(sys.argv[1], encoding="utf-8") as f:
            errors = validate(json.load(f))
    except (OSError, ValueError) as exc:
        errors = [str(exc)]
    print(json.dumps({"status":"blocked" if errors else "structure_ready_for_review","errors":errors,
                      "limitation":"Does not establish evidence authenticity, independence, authorization or outcome."}, indent=2))
    return int(bool(errors))
if __name__ == "__main__":
    raise SystemExit(main())
