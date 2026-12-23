# Changelog

## Unreleased

- Streaming responses (`--stream`, SSE parsing and tool-call assembly).
- Session resume from redacted transcripts (`--resume`).
- Per-tool approval gate for write/command tools (`--approve`).
- Context compaction for long sessions.

- Provider presets (Malibu, OpenAI, OpenRouter, Ollama, LM Studio) and
  ordered fallback on transient failure.
- Exact-match `patch_file` tool with unified-diff output.
- Markdown skills loader and `.fauzii/todo.md` task list.
- Redacted JSONL session transcripts.
- Interactive stdin mode, `--show-config`, JSON config file support.
- Architecture, providers, and security documentation; CI workflow.

## 0.1.0

- Initial release: agent loop, workspace-confined filesystem tools,
  allowlisted command runner, audit-gate documentation, unit tests.
