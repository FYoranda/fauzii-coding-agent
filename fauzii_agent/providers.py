"""Provider presets and ordered fallback.

A preset is only a base URL plus a default model. Any OpenAI-compatible
endpoint works; presets just save typing. Fallback tries providers in the
order given and only moves on for transient failures (429, 5xx, network),
never for a bad request.
"""
from __future__ import annotations

from dataclasses import dataclass

from .client import ChatClient, ClientError
from .config import Config


@dataclass(frozen=True)
class Provider:
    name: str
    base_url: str
    default_model: str
    key_env: str


PRESETS: dict[str, Provider] = {
    "malibu": Provider("malibu", "https://api.malibu.tech/v1",
                       "deepseek/deepseek-v4.1-flash-1214", "MALIBU_API_KEY"),
    "openai": Provider("openai", "https://api.openai.com/v1",
                       "gpt-4o-mini", "OPENAI_API_KEY"),
    "openrouter": Provider("openrouter", "https://openrouter.ai/api/v1",
                           "deepseek/deepseek-chat", "OPENROUTER_API_KEY"),
    "ollama": Provider("ollama", "http://localhost:11434/v1",
                       "qwen2.5-coder", "OLLAMA_API_KEY"),
    "lmstudio": Provider("lmstudio", "http://localhost:1234/v1",
                         "local-model", "LMSTUDIO_API_KEY"),
}


def config_for(provider_name: str, environ: dict, model: str | None = None) -> Config:
    preset = PRESETS[provider_name]
    return Config(
        base_url=preset.base_url,
        api_key=environ.get(preset.key_env, environ.get("FAUZII_API_KEY", "")),
        model=model or preset.default_model,
    )


class FallbackClient:
    """Try each client in order; transient failure moves to the next."""

    def __init__(self, clients: list[ChatClient]):
        if not clients:
            raise ValueError("FallbackClient needs at least one client")
        self.clients = clients
        self.last_used: int | None = None

    def chat(self, messages: list[dict], tools: list[dict] | None = None) -> dict:
        last: ClientError | None = None
        for index, client in enumerate(self.clients):
            try:
                result = client.chat(messages, tools=tools)
                self.last_used = index
                return result
            except ClientError as exc:
                if exc.status is not None and exc.status != 429 and exc.status < 500:
                    raise
                last = exc
        raise last or ClientError(None, "all providers failed")
