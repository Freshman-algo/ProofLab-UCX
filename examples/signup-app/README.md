# Signup app example

This is a tiny local fixture for vibe coders practising ProofLab. It is not a production service.

## What it now covers

- signup and duplicate-email rejection
- login and `/me` auth
- a simple signup rate limit
- `/health`

It still has no real deploy target, backups or payments.

## Run the checks

From the repository root:

```sh
python3 -m unittest discover -s examples/signup-app -p 'test_*.py' -v
```

## Optional manual run

```sh
python3 examples/signup-app/app.py
```

Then POST JSON `{"email":"ada@example.com","password":"password1"}` to `http://127.0.0.1:8765/signup`.

## ProofLab path

1. A preview of the form is not proof. Submit it.
2. Record the journey in an evidence JSON file.
3. This fixture has accounts and a public endpoint, so production readiness also needs auth and rate-limit evidence.
4. Passing these tests does not make the app ready for real users.
