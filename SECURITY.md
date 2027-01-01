# Security

ProofLab is a local skills plugin and an optional evidence-structure checker. It does not run a network service.

## Supported versions

Security fixes land on the current default branch. Older tags, if created later, are unsupported unless a note says otherwise.

## Report a problem

Do not open a public issue with exploit details, secrets, private logs or customer data.

Use GitHub private vulnerability reporting for `Freshman-algo/ProofLab-UCX` if it is available. If that path is unavailable, contact the repository owner privately through GitHub and include:

- the affected file or skill
- the host, if relevant
- a minimal reproduction that does not include live secrets
- the impact you observed

## Scope

In scope: skill instructions that could cause unsafe agent behaviour, the checker CLI, plugin manifests, and install docs.

Out of scope: a host model ignoring ProofLab instructions, third-party marketplace review, and claims that a synthetic fixture proves a real system.
