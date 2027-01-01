# Third-party licenses

This repository does not vendor third-party libraries.

The Python programs in this tree import only the Python 3 standard library:

- `skills/proof-plan/scripts/validate_proof.py`
- `scripts/self_check.py`
- `scripts/claim_board.py`
- `scripts/verify_install.py`
- `scripts/check_evals.py`
- the example apps under `examples/`

There is no `requirements.txt` and no committed `node_modules` or site-packages tree.

GitHub Actions CI uses `actions/checkout@v4` and `actions/setup-python@v5`. Those actions are downloaded by GitHub during CI. They are not copied into this repository.

The plugin manifests point at the Agent Plugins schema URL `https://agent-plugins.org/schemas/1.0.0/plugin.schema.json`. That schema file is not stored in this repository.

No other third-party license text is present in this tree.
