# Security Policy

ZP42 enforces authorisation lanes, rules of engagement, and human gates.
A flaw in any of them is a security issue.

## Reporting a vulnerability

Report privately via GitHub Security Advisories on this repository
(**Security → Report a vulnerability**). Do **not** open a public issue.

Include: description, affected commit, reproduction steps, and impact.
We aim to acknowledge within a few business days.

## In scope

- Running an action outside its authorised lane.
- Bypassing the rules-of-engagement engine or a human gate.
- Tampering with, or suppressing, audit log entries.
- Referencing a model that is not on the compliance allowlist.
- Evading the prohibited-terms scanner.

## Out of scope

- Misconfiguration by a downstream deployer.
- Weaknesses in third-party tools or models ZP42 integrates with.
