# Contributing to ProofLab UCX
We welcome small, evidence-backed improvements to the workflows, fixtures and documentation.
1. Identify a specific failure or ambiguity. Search existing issues/PRs before duplicating work.
2. Include a minimal reproducible case and clear expected outcome. For a workflow fix, show before/after prompts and actual observed results with model/host context where safe. Distinguish synthetic checks from real behavior.
3. Keep one concern per PR. Run `python3 -m unittest discover -s skills/proof-plan/scripts -p 'test_*.py'`, `python3 scripts/verify_install.py` and the relevant examples; preserve failure states and uncertainty. No new dependency, external execution or permission expansion without a clear need and review.
4. Explain how the diff improves results and what was not verified. Disclose AI assistance. Do not submit copied third-party content, credentials, private source transcripts or raw customer data.
5. Report suspected security problems through [SECURITY.md](SECURITY.md) rather than publishing exploit details or sensitive evidence.

The public repo contains general methods only. It is not the private research ledger or a service that acts on a user's behalf.
