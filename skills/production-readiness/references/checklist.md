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
| auth | If the app has accounts, unsigned or wrong-user access is rejected on the server | Hidden button, no session check |
| rate_limits | If the app has a public endpoint, repeated abuse is limited | Unlimited signup, login or payment attempts |
| backups | If the app stores persistent data, a restore was rehearsed or explicitly blocked | No backup, or backup never restored |
| payments_safety | If the app takes payments, charges are idempotent, amounts match, and retries cannot double-charge | Retry after timeout creates a second charge |

Declare scope in the evidence record:
- `scope.accounts`
- `scope.public_endpoint`
- `scope.persistent_data`
- `scope.payments`

Each must be an explicit boolean. A true flag makes the matching extra gate required.

Status values: `pass`, `fail`, `not-run`, `blocked`. Unknown is not pass.

## Non-web systems
For a research lab or tester-only engine, keep the same evidence rule and change the question:
- tests: did the documented command reproduce on a clean checkout?
- secrets: are credentials, account exports and private data out of Git?
- error handling: does a failed or sealed check fail closed?
- logging: can a later reviewer see what ran?
- deploy: is the current commit the one that was qualified?
- rollback: can the previous safe default be restored?
- payments: for trading or cash, are simulated results kept separate from live money?
A crashed command is not a STOP, PASS or GO verdict.
