"""OpenAI-compatible chat client with bounded retries.

Retries only transient failures (429, 5xx, network errors) with exponential
backoff. A 4xx other than 429 is returned immediately: retrying a bad request
only burns quota.
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request

from .config import Config


class ClientError(Exception):
    def __init__(self, status: int | None, message: str):
        super().__init__(message)
        self.status = status


class ChatClient:
    def __init__(self, config: Config, max_retries: int = 3, sleep=time.sleep):
        self.config = config
        self.max_retries = max_retries
        self._sleep = sleep

    def chat(self, messages: list[dict], tools: list[dict] | None = None) -> dict:
        payload: dict = {
            "model": self.config.model,
            "messages": messages,
            "temperature": self.config.temperature,
        }
        if tools:
            payload["tools"] = tools
        body = json.dumps(payload).encode()
        last_error: Exception | None = None
        for attempt in range(self.max_retries + 1):
            req = urllib.request.Request(
                f"{self.config.base_url}/chat/completions", data=body,
                headers={"Content-Type": "application/json",
                         "Authorization": f"Bearer {self.config.api_key}",
                         **self.config.extra_headers},
            )
            try:
                with urllib.request.urlopen(req, timeout=self.config.request_timeout) as resp:
                    return json.loads(resp.read().decode())
            except urllib.error.HTTPError as exc:
                detail = exc.read().decode(errors="replace")[:500]
                if exc.code != 429 and exc.code < 500:
                    raise ClientError(exc.code, f"HTTP {exc.code}: {detail}") from exc
                last_error = ClientError(exc.code, f"HTTP {exc.code}: {detail}")
            except (urllib.error.URLError, TimeoutError) as exc:
                last_error = ClientError(None, f"network error: {exc}")
            if attempt < self.max_retries:
                self._sleep(min(2 ** attempt, 30))
        raise last_error or ClientError(None, "request failed")
