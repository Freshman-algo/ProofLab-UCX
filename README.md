# ProofLab UCX

**Research eliminates confident noise. Build. Prove. Learn.**

ProofLab is a lightweight, open-source research and verification framework for humans and AI-assisted teams. It helps you challenge a premise, define observable acceptance criteria, verify evidence, turn recurring failures into regression checks, and measure actual business outcomes. It is not an autonomous agent or an execution service.

## Why use it?

A build passing is not proof of the user's outcome. A confident model is not proof of a claim. ProofLab gives you six repeatable workflows:
 
| Workflow | Use it when |
| --- | --- |
| Research Intake | Extract claims, sources, uncertainty and candidate methods |
| Proof Plan | Define done, challenge assumptions, design tests and compare model costs |
| Proof Review | Independently challenge evidence and identify missing proof |
| Agent Rules | Distill repeatable skills, reproduce failures and bound automation |
| Business Evidence | Validate customer problems, willingness to pay and measured results |
| Operator | Route tasks and prepare portable evidence checkpoints |

## Start in five minutes

1. Choose a real task or an isolated fixture. Clone or download this repository.
2. In a coding assistant that can read local files, ask:
   > Read `skills/prooflab-operator/SKILL.md`. Use ProofLab to assess this task: [goal]. Give the most important assumption, the smallest useful test, acceptance criteria, evidence and what remains unproven. Don't execute external actions.
3. Invoke one of the relevant skills directly by pointing the assistant at its `SKILL.md`. If your host supports skill/plugin installation, use its own documented installation workflow. The manifests are provided for compatible hosts; not every host is verified.
4. Record the proof using the evidence record structure below. A reviewer should reproduce or verify the underlying evidence, not only read the builder's summary.

No API key, account connection, hosted service, model download or background automation is required to read these workflows. The optional validator requires Python 3 and uses only the standard library.

## Run the example locally

From repository root:
```sh
python skills/proof-plan/scripts/validate_proof.py examples/structure-ready.json
python skills/proof-plan/scripts/validate_proof.py examples/blocked.json
python -m unittest discover -s skills/proof-plan/scripts -p 'test_*.py'
```
The first JSON fixture exits 0, meaning its **structure** is ready for a review. The second exits 1 because an acceptance criterion has not been run. Both are fictional fixtures; neither proves any real system works. The checker never validates evidence authenticity, reviewer independence or permission to act.

## Contributing

Start with one reproducible problem. Show a minimal failing case, a narrow change, the check that proves it, and remaining uncertainty. Read [CONTRIBUTING.md](CONTRIBUTING.md). Don't send private logs, prompts or credentials.

## Scope and limitations

This is the initial public framework derived from ProofLab 0.2.0. All examples are synthetic. The optional validator checks structure only. Workflow behavior can vary by model and host; the skills do not themselves enforce permissions, provide persistent memory, or guarantee correctness or profitability. Report only checks actually run.

Licensed under MIT. See [LICENSE](LICENSE).
