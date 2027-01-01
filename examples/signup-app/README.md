# Signup app example

This is a tiny local fixture for vibe coders practising ProofLab. It is not a production service.

## Run the checks

From the repository root:

```sh
python3 -m unittest discover -s examples/signup-app -p 'test_*.py' -v
```

The tests start the app on localhost, submit a signup, reject a duplicate email, and check `/health`.

## Optional manual run

```sh
python3 examples/signup-app/app.py
```

Then POST JSON `{"email":"ada@example.com"}` to `http://127.0.0.1:8765/signup`.

## ProofLab path

1. A preview of the form is not proof. Submit it.
2. Record the journey in an evidence JSON file.
3. For production readiness, also check secrets, error handling, logging, deploy and rollback. This fixture has no secrets and no deploy target; those gates stay `not-run` until you add them.
4. Passing these tests does not make the app ready for real users.
