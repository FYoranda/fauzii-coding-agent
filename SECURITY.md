# Security

## Boundaries the code enforces

- **Workspace confinement.** Every file path is resolved against the
  workspace root; anything escaping it (`../`, symlinks out) is rejected.
- **Command allowlist.** Commands run without a shell, only from an
  explicit allowlist (`python3`, `pytest`, `node`, `git`, `grep`, ...),
  with a timeout and capped output. There is no arbitrary shell.
- **Secrets from the environment only.** API keys are never read from the
  JSON config file, and transcripts redact key-shaped strings before
  writing.
- **Read-only git.** Status, diff, and log helpers exist; commit, push,
  and reset deliberately do not. A human decides what gets committed.

## Security research rules

The agent is used for authorized security research only: systems I own or
programs with explicit scope and authorization, my own accounts and data,
and a strict audit gate before anything is submitted
([docs/audit-gate.md](docs/audit-gate.md)). Self-only access inside your
own sandbox is not a finding.

## Reporting

Open a GitHub issue for bugs in this repository. Do not include API keys
or other secrets in issues or transcripts.
