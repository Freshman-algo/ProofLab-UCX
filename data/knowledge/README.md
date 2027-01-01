# ProofLab knowledge records

`prooflab.jsonl` holds instruction/response pairs built from files in this repository.

Each line is one JSON object with:

- `id`
- `instruction`
- `response`
- `source_path`
- `source_commit`
- `kind`

The shared schema is `schemas/knowledge-record.schema.json`. Razor and UcheX can reuse that schema for their own records.

## Build and check

```sh
python3 scripts/build_knowledge.py
python3 scripts/validate_knowledge.py
```

The validator blocks secrets, emails, and account numbers. It also requires every `source_path` to exist in this repository.

These records are study notes taken from the cited files. They do not replace the source files, and they do not prove a model will follow them.
