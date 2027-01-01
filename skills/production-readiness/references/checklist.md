# Production readiness checklist
Use this for a vibe-coded or AI-assisted prototype that already demos the happy path. Record evidence; do not treat the checklist itself as proof.

| Gate | Pass only if | Typical missing proof |
| --- | --- | --- |
| tests | The user journey and at least one failure path ran, with command or steps, environment and result | Unit tests passed, form never submitted |
| secrets | No secret values in the repo, client bundle or logs; exposed secrets rotated | `.env` committed, key in frontend code |
| error_handling | Failed and partial actions leave a safe state and a usable error | Happy path only; payment or write retries blindly |
| logging | Failures leave a redacted, timestamped record an operator can find | `print` of request bodies, or no logs |
| deploy | The release target, version, config and health check are named and evidenced | Works on the builder preview only |
| rollback | A previous version or undo path is identified and rehearsed or explicitly blocked | No way back after a bad deploy |

Also check, when relevant:
- Accounts: sign up, sign in, reset, sign out, delete.
- Authorization: the server or database enforces access; a hidden button is not a lock.
- Data rules: every private table or endpoint has an access check.

Status values: `pass`, `fail`, `not-run`, `blocked`. Unknown is not pass.
