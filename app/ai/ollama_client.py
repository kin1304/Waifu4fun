from __future__ import annotations

from dataclasses import dataclass

import requests


@dataclass(slots=True)
class OllamaConfig:
    base_url: str = "http://localhost:11434"
    model: str = "qwen3:8b"
    api_key: str = ""
    timeout_seconds: int = 60
    use_generate_endpoint: bool = False


class OllamaClient:
    def __init__(self, config: OllamaConfig | None = None) -> None:
        self.config = config or OllamaConfig()

    def chat(self, messages: list[dict[str, str]]) -> str:
        headers = {"Content-Type": "application/json"}
        if self.config.api_key:
            headers["Authorization"] = f"Bearer {self.config.api_key}"

        if self.config.use_generate_endpoint:
            prompt = self._messages_to_prompt(messages)
            response = requests.post(
                f"{self.config.base_url.rstrip('/')}/api/generate",
                headers=headers,
                json={
                    "model": self.config.model,
                    "prompt": prompt,
                    "stream": False,
                },
                timeout=self.config.timeout_seconds,
            )
            response.raise_for_status()
            payload = response.json()
            return payload.get("response", "")

        response = requests.post(
            f"{self.config.base_url.rstrip('/')}/api/chat",
            headers=headers,
            json={"model": self.config.model, "messages": messages, "stream": False},
            timeout=self.config.timeout_seconds,
        )
        response.raise_for_status()
        payload = response.json()
        return payload["message"]["content"]

    def _messages_to_prompt(self, messages: list[dict[str, str]]) -> str:
        rendered: list[str] = []
        for message in messages:
            role = message.get("role", "user")
            content = message.get("content", "")
            rendered.append(f"{role}: {content}")
        rendered.append("assistant:")
        return "\n".join(rendered)