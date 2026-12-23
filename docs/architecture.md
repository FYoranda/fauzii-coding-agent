# Architecture

Fauzii is a small harness around one loop. Each piece is replaceable and
none of them can widen the safety boundaries.

```
task ──▶ Agent loop ──▶ ChatClient / FallbackClient ──▶ provider API
              │  ▲
              ▼  │ tool results
           dispatch ──▶ Workspace tools (confined to the workspace root)
              │
              └──▶ Transcript (redacted JSONL, optional)
```

## Modules

- `agent.py` — the loop: system prompt, tool calls, step limit, final report.
- `client.py` — OpenAI-compatible chat client. Retries only transient
  failures (429, 5xx, network) with exponential backoff; other 4xx return
  immediately so a bad request never burns quota twice.
- `providers.py` — provider presets (Malibu, OpenAI, OpenRouter, Ollama,
  LM Studio) and `FallbackClient`, which tries providers in order and only
  falls through on transient failure.
- `tools.py` — the tool surface: `list_files`, `read_file`, `write_file`,
  `patch_file`, `search`, `run_command`. Every path is resolved inside the
  workspace root; escapes are rejected. Commands run without a shell, from
  an allowlist, with a timeout and capped output.
- `patch.py` — exact-match patching alias. A patch applies only when the
  old block occurs exactly once.
- `config.py` — configuration from arguments, environment, then an
  optional JSON file. Secrets are read from the environment only.
- `session.py` — redacted JSONL transcripts for later audit.
- `skills.py` — markdown skills (`SKILL.md` folders) appended to the system
  prompt. Skills carry instructions only, never code.
- `todo.py` — a markdown task list in `.fauzii/todo.md` that survives
  sessions and shows up in git diff.
- `gittools.py` — read-only git helpers. Commit and push stay human actions.
- `cli.py` — one-shot tasks, `--interactive` stdin mode, `--provider`,
  `--fallback`, `--skills-dir`, `--transcript-dir`, `--show-config`.

## Design rules

1. Read before writing. The system prompt requires inspecting the relevant
   code before any edit.
2. Smallest change. Prefer `patch_file` with a unique block over rewrites.
3. Verify, then report. Tests or a focused check run after every edit, and
   the final report separates verified facts from assumptions.
4. Boundaries in code, not in prompts. Path confinement and the command
   allowlist are enforced by `tools.py`, not requested from the model.
