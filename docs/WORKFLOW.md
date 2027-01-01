# How we work

This is for an owner who uses AI coding agents and does not write the code. The job is to brief the agent, demand evidence, and refuse a merge that has not been checked.

## 1. Brief the agent

Say four things:

1. The outcome you want.
2. What the agent may touch.
3. What the agent must not do: live trading, spending, publishing, deleting, or changing safety defaults unless you said so.
4. The proof you will accept: a command, a test result, a file, or a screenshot with the command that produced it.

A useful brief:

> Work only in this repository. Do not push unless I ask. Do not trade, pay, or publish. When you finish, show the commands you ran, the exit codes, and what is still unproven.

## 2. Demand evidence

Do not accept "done", "tests pass", or "should work".

Ask:

- What command did you run?
- What was the exit code?
- What failed?
- What did you not run?

If the agent cannot show the command and the result, the work is not proven.

## 3. Verify before merge

Before anything lands on `main`:

1. Read the changed files list.
2. Run the project's own check command, or ask the agent to run it and paste the result.
3. Confirm safety guards are still in place. For Razor that means tester-only and entries off by default. For UcheX that means the holdout stays sealed and the gate can still say STOP.
4. Confirm docs match the code. A changelog that says the old default is still current is a failed check.
5. If CI exists, wait until it is green. If CI does not exist, that is itself a finding.

## 4. Keep safety guards

Write the guards into the brief every time:

- No live trading.
- No spending money.
- No publishing packages or marketplace listings unless you asked.
- No secret values in chat, commits, or screenshots.
- Research results are not customer revenue.
- A passing simulation is not a live result.

If an agent offers to relax a guard to make a test pass, stop.

## 5. Use ProofLab

For a prototype that looks finished:

> Read ProofLab's production-readiness skill. Tell me what is proven, what is not, and the smallest next check.

For an evidence file:

```sh
python3 skills/proof-plan/scripts/validate_proof.py path/to/evidence.json --format text
```

Exit 0 means the record is complete enough to review. It does not mean the product is safe to ship.
