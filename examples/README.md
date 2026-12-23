# Examples

```bash
# One task against a provider preset
export MALIBU_API_KEY="..."
python3 -m fauzii_agent.cli --provider malibu "add tests for the parser" --workspace .

# Ordered fallback when a free allowance runs out mid-task
python3 -m fauzii_agent.cli --fallback malibu,openrouter,ollama "fix the failing build"

# With skills and a redacted transcript for later audit
python3 -m fauzii_agent.cli --provider malibu \
  --skills-dir examples/skills \
  --transcript-dir transcripts \
  "audit this report draft against the gate"

# Interactive: one task per line
python3 -m fauzii_agent.cli --provider malibu --interactive

# Inspect the effective config (secrets redacted)
python3 -m fauzii_agent.cli --provider malibu --show-config
```

Example skills live in `examples/skills/` — each folder holds a `SKILL.md`
with instructions the agent loads into its system prompt.
