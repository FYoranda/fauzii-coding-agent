"""Configuration from environment and an optional JSON file.

Precedence: explicit arguments > environment > config file > defaults.
Secrets are only ever read from the environment, never from the config file.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_BASE_URL = "https://api.openai.com/v1"
DEFAULT_MODEL = "deepseek/deepseek-v4.1-flash-1214"


@dataclass
class Config:
    base_url: str = DEFAULT_BASE_URL
    api_key: str = ""
    model: str = DEFAULT_MODEL
    max_steps: int = 40
    temperature: float = 0.2
    request_timeout: int = 300
    extra_headers: dict = field(default_factory=dict)

    @classmethod
    def load(cls, path: str | Path | None = None, **overrides) -> "Config":
        data: dict = {}
        cfg_path = Path(path) if path else Path.home() / ".fauzii" / "config.json"
        if cfg_path.is_file():
            data = json.loads(cfg_path.read_text(encoding="utf-8"))
            data.pop("api_key", None)  # secrets never come from disk config
        cfg = cls(
            base_url=os.environ.get("FAUZII_BASE_URL", data.get("base_url", DEFAULT_BASE_URL)),
            api_key=os.environ.get("FAUZII_API_KEY", ""),
            model=os.environ.get("FAUZII_MODEL", data.get("model", DEFAULT_MODEL)),
            max_steps=int(os.environ.get("FAUZII_MAX_STEPS", data.get("max_steps", 40))),
            temperature=float(data.get("temperature", 0.2)),
            request_timeout=int(data.get("request_timeout", 300)),
            extra_headers=dict(data.get("extra_headers", {})),
        )
        for key, value in overrides.items():
            if value is not None and hasattr(cfg, key):
                setattr(cfg, key, value)
        cfg.base_url = cfg.base_url.rstrip("/")
        return cfg

    def redacted(self) -> dict:
        return {
            "base_url": self.base_url,
            "api_key": "***" if self.api_key else "",
            "model": self.model,
            "max_steps": self.max_steps,
            "temperature": self.temperature,
            "request_timeout": self.request_timeout,
        }
