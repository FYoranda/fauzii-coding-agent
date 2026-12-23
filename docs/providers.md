# Providers

Any OpenAI-compatible endpoint works. Presets only save typing:

| Preset | Base URL | Default model | Key env |
| --- | --- | --- | --- |
| `malibu` | `https://api.malibu.tech/v1` | `deepseek/deepseek-v4.1-flash-1214` | `MALIBU_API_KEY` |
| `openai` | `https://api.openai.com/v1` | `gpt-4o-mini` | `OPENAI_API_KEY` |
| `openrouter` | `https://openrouter.ai/api/v1` | `deepseek/deepseek-chat` | `OPENROUTER_API_KEY` |
| `ollama` | `http://localhost:11434/v1` | `qwen2.5-coder` | `OLLAMA_API_KEY` |
| `lmstudio` | `http://localhost:1234/v1` | `local-model` | `LMSTUDIO_API_KEY` |

```bash
export MALIBU_API_KEY="..."
python3 -m fauzii_agent.cli --provider malibu "add tests for the parser"
```

## Ordered fallback

Free allowances run out mid-task. `--fallback` tries providers in the
order given and only moves on for transient failures (429, 5xx, network):

```bash
python3 -m fauzii_agent.cli --fallback malibu,openrouter,ollama "fix the build"
```

A bad request (other 4xx) stops immediately instead of being replayed
against every provider.

## Custom endpoint

```bash
export FAUZII_BASE_URL="https://your-endpoint.example/v1"
export FAUZII_API_KEY="..."
export FAUZII_MODEL="your-model"
python3 -m fauzii_agent.cli --show-config   # secrets are redacted
```
