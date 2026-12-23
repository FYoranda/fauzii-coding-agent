# Fauzii Coding Agent

A small open-source coding agent I build and run for my daily coding and
security research workflows. Pure Python, no dependencies, works against any
OpenAI-compatible API endpoint.

## What it does

- Reads the codebase before changing anything (`list_files`, `read_file`, `search`)
- Makes the smallest change that solves the task (`write_file`)
- Runs the project's tests and reports the real output (`run_command`)
- Separates verified facts from assumptions in its final report

## Safety boundaries

- Every file path is confined to the workspace root; `../` escapes are rejected
- Commands run without a shell, from an explicit allowlist, with a timeout
- For security research the agent only tests systems I own or am explicitly
  authorized to test, with my own accounts and data. A finding only counts
  when it crosses a boundary the actor does not already hold: beyond granted
  access, a restricted caller, or another tenant. Self-only access inside
  your own sandbox is not a finding. See
  [docs/audit-gate.md](docs/audit-gate.md).

## Usage

```bash
export FAUZII_BASE_URL="https://api.malibu.tech/v1"   # any OpenAI-compatible endpoint
export FAUZII_API_KEY="..."
export FAUZII_MODEL="deepseek/deepseek-v4.1-flash-1214"

python3 -m fauzii_agent.cli "fix the failing test in tests/" --workspace .
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Layout

- `fauzii_agent/agent.py` — the agent loop (chat completions + tool calling)
- `fauzii_agent/tools.py` — workspace-confined filesystem and command tools
- `fauzii_agent/cli.py` — command line entry point
- `docs/audit-gate.md` — the report-audit gate used before anything is submitted
- `tests/` — unit tests for the tool boundaries

## License

MIT
