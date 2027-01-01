---
name: prooflab-operator
description: "Use for general ProofLab requests, mixed research and engineering tasks, or when choosing which ProofLab skill should turn a claim into repeatable proof."
license: MIT
compatibility: Designed for coding assistants that can read local skill files. No network or extra packages required.
---
# ProofLab operator
Purpose: Research eliminates confident noise. Build carefully. Prove the outcome. Learn from mistakes. The plugin is a cross-project method, not an execution permission or substitute for project-specific rules.
Route the job: new transcripts and claims → research-intake; acceptance criteria and practical demonstrations → proof-plan; prototype that must take real users → production-readiness; fresh audit and contradictions → proof-review; recurring mistakes and agent instructions → agent-rules; customers, costs and results → business-evidence; scored project claims for a dashboard → `scripts/claim_board.py`. For mixed tasks, use the minimal combination. A claim without evidence is UNPROVEN.
Work in the user's existing project and respect its latest constraints. Don't implement or automate merely because a research candidate was extracted. For new work, define the outcome, select one smallest useful experiment and agree on scope. Prefer evidence from provided material and authorized primary sources. State actual tool capability and missing context.
Use a common ledger: ID, date, project, source, claim or decision, status, proof pointer, limitations, owner, next action. Keep source claims (reported/corroborated/contradicted/unresolved) separate from execution states (planned/attempted/passed/failed/blocked/not-run) and business states (hypothesis/pilot/accepted/paid/retained). Do not claim durable learning unless stored in a user-approved artifact, and do not modify other plugins or repo files without authorization.
Return concise conclusions then evidence, uncertainty and next action. Challenge false certainty and favor cheap falsification. If the user uploads more transcripts, maintain the research register and compare new material with prior findings; use existing ledger if accessible or provide a portable updated one. A plugin authored as skills is not an always-running autonomous system.

## Evidence continuity
For complex work use [the proof checkpoint](references/proof-checkpoint.md) at a meaningful milestone or a requested handoff. Reuse the user's current project-prioritization, ledger, and handoff tools if available. ProofLab adds evidence-specific fields and a receiving-agent check, not another migration system. Read only the relevant project context; do not assume access to previous chats, private files or tools.
