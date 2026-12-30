# Premise gate
Use before substantial engineering, business experiments, or new agent capabilities; skip for routine low-risk tasks.

1. Restate the user outcome, measurable baseline, target, time/cost limit and non-goals. Separate outcome from proposed implementation.
2. List up to three assumptions whose failure changes the decision. For each: evidence for, strongest plausible counterexample, uncertainty and test. Name the one fatal assumption first.
3. Check capability overlap: what already exists in the project or another authorized tool? Prefer invoking/reusing an existing workflow to building a new one. List actual capabilities, not imagined tool access.
4. Compare do nothing, simpler/manual/non-AI option, and proposed build. Consider total cost, reliability, opportunity cost, permission, and reversal.
5. Specify cheapest discriminating experiment: bounded fixture or sample, baseline/control, evidence pointer, threshold fixed before looking, budget, stop condition and owner. Use holdout data for predictions; never inspect a reserved dataset to select a method.
6. Decide PROCEED TO BOUNDED TEST only when authorized scope and success/failure criteria are clear; HOLD if required inputs, permission, or proof are missing; STOP if evidence invalidates the premise or the cheaper option already solves it. Distinguish proposed test from run test. Reopen STOP only on new evidence.

Example (hypothetical): "Build a complex prediction model." Fatal assumption: reliable predictive signal exists beyond the simple baseline. Test a simple chronological model with leakage controls and a reserved holdout; do not spend on infrastructure before evidence warrants it.
Example (hypothetical): "Build automated client onboarding." First prove one real recurring intake problem, permission and measurable baseline; a working mock form alone does not prove demand or revenue.
