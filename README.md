![Fauzii Coding Agent](assets/banner.svg)

# Fauzii Coding Agent

[![tests](https://github.com/FYoranda/fauzii-coding-agent/actions/workflows/tests.yml/badge.svg)](https://github.com/FYoranda/fauzii-coding-agent/actions/workflows/tests.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

A small open-source coding agent I build and run for my daily coding and
security research workflows. Pure Python, no dependencies, works against any
OpenAI-compatible API endpoint.

Give it a task and a workspace. It reads the codebase, makes the smallest
change that solves the task, runs the tests, and reports what was actually
verified — separating facts from assumptions.

## Quick start

```bash
git clone https://github.com/FYoranda/fauzii-coding-agent
cd fauzii-coding-agent

export MALIBU_API_KEY="..."
python3 -m fauzii_agent.cli --provider malibu "add tests for the parser" --workspace .
```

Python 3.10+. No packages to install.

Try it offline first, no API key needed:

```bash
python3 examples/demo.py
# Verified: wrote hello.py and ran it, output was 'hello from fauzii' with exit=0.
```

## Highlights

- **Workspace-confined tools.** `list_files`, `read_file`, `write_file`,
  `patch_file`, `search`, `run_command`. Every path is resolved inside the
  workspace root; escapes are rejected in code, not requested in a prompt.
- **Exact-match patching.** A patch applies only when the old block occurs
  exactly once, and returns a unified diff. Ambiguous edits fail loudly.
- **Allowlisted commands.** Tests and git run without a shell, from an
  explicit allowlist, with a timeout and capped output. No arbitrary shell.
- **Provider presets + ordered fallback.** Malibu, OpenAI, OpenRouter,
  Ollama, LM Studio, or any OpenAI-compatible endpoint. When a free
  allowance runs out mid-task (429/5xx), `--fallback` moves to the next
  provider in order. Bad requests stop immediately.
- **Skills.** Markdown `SKILL.md` folders loaded into the system prompt —
  instructions only, never code. Examples in `examples/skills/`.
- **Streaming, resume, approval.** `--stream` token-by-token output, `--resume` continues from a saved transcript, `--approve` asks before write/command tools run, and long histories are compacted automatically.
- **Auditable runs.** Optional redacted JSONL transcripts record every tool
  call and result; key-shaped strings are scrubbed before writing.
- **A strict report-audit gate** for security research
  ([docs/audit-gate.md](docs/audit-gate.md)): actor trust, token provenance,
  boundary crossed, official alternatives, claim-to-evidence mapping,
  strongest-rejection-first rating, scope and duplicate checks. One gate
  failure means the candidate is held or dropped.

## Usage

```bash
# One task
python3 -m fauzii_agent.cli --provider malibu "fix the failing test" --workspace .

# Ordered fallback
python3 -m fauzii_agent.cli --fallback malibu,openrouter,ollama "fix the build"

# Skills + transcript
python3 -m fauzii_agent.cli --provider malibu \
  --skills-dir examples/skills --transcript-dir transcripts \
  "audit this report draft against the gate"

# Interactive, one task per line
python3 -m fauzii_agent.cli --provider malibu --interactive

# Effective config, secrets redacted
python3 -m fauzii_agent.cli --provider malibu --show-config
```

Custom endpoint:

```bash
export FAUZII_BASE_URL="https://api.malibu.tech/v1"
export FAUZII_API_KEY="..."
export FAUZII_MODEL="deepseek/deepseek-v4.1-flash-1214"
python3 -m fauzii_agent.cli "your task"
```

## Safety boundaries

- File paths confined to the workspace; `../` and symlink escapes rejected.
- Commands allowlisted, shell-free, timed out, output-capped.
- Secrets read from the environment only, never from config files;
  transcripts redact them.
- Git helpers are read-only. Commit and push stay human actions.
- Security research only on systems I own or programs with explicit scope
  and authorization, with my own accounts and data. A finding only counts
  when it crosses a boundary the actor does not already hold: beyond
  granted access, a restricted caller, or another tenant. Self-only access
  inside your own sandbox is not a finding. See [SECURITY.md](SECURITY.md).

## Documentation

- [Architecture](docs/architecture.md) — modules, loop, design rules
- [Providers](docs/providers.md) — presets, fallback, custom endpoints
- [Audit gate](docs/audit-gate.md) — the pre-submission report gate
- [Examples](examples/README.md) — commands and example skills
- [Roadmap](docs/roadmap.md)
- [Changelog](CHANGELOG.md)

## Project layout

```
fauzii_agent/
  agent.py       agent loop and system prompt
  client.py      OpenAI-compatible client, transient-only retries
  providers.py   provider presets and ordered fallback
  tools.py       workspace-confined tools and tool schemas
  patch.py       exact-match patching
  config.py      env / JSON config, secrets from env only
  session.py     redacted JSONL transcripts
  skills.py      markdown skills loader
  todo.py        .fauzii/todo.md task list
  gittools.py    read-only git helpers
  streaming.py   SSE streaming and tool-call assembly
  approval.py    per-tool approval gate
  resume.py      session resume from transcripts
  compaction.py  context compaction for long sessions
  cli.py         command line entry point
docs/            architecture, providers, audit gate
examples/        usage examples and example skills
tests/           unit tests for tools, agent, providers, skills, todo
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Pure Python, no runtime
dependencies, every change ships with a test.

## License

MIT
