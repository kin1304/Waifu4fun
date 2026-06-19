from __future__ import annotations

from dataclasses import dataclass

from app.ai.ollama_client import OllamaClient, OllamaConfig
from app.config import AppConfig


@dataclass(slots=True)
class AIReply:
    text: str


class AIService:
    def __init__(self, config: AppConfig) -> None:
        self.config = config

    def reply(self, messages: list[dict[str, str]]) -> str:
        provider = self.config.provider.lower()
        try:
            if provider == "openai":
                return self._reply_openai(messages)
            if provider == "ollama_cloud":
                return self._reply_ollama(messages, use_generate_endpoint=True)
            return self._reply_ollama(messages)
        except Exception:
            return self._fallback_message(provider)

    def _reply_ollama(self, messages: list[dict[str, str]], *, use_generate_endpoint: bool = False) -> str:
        client = OllamaClient(
            OllamaConfig(
                base_url=self.config.base_url,
                model=self.config.model,
                api_key=self.config.api_key,
                use_generate_endpoint=use_generate_endpoint,
            )
        )
        return client.chat(messages)

    def _reply_openai(self, messages: list[dict[str, str]]) -> str:
        import requests

        headers = {"Content-Type": "application/json"}
        if self.config.api_key:
            headers["Authorization"] = f"Bearer {self.config.api_key}"

        base_url = self.config.base_url.rstrip("/")
        response = requests.post(
            f"{base_url}/v1/chat/completions",
            headers=headers,
            json={
                "model": self.config.model,
                "messages": messages,
                "temperature": 0.7,
            },
            timeout=60,
        )
        response.raise_for_status()
        payload = response.json()
        return payload["choices"][0]["message"]["content"]

    def _fallback_message(self, provider: str) -> str:
        provider = provider.lower()
        if provider == "ollama_local":
            return (
                "Mình chưa kết nối được tới Ollama local ở "
                f"{self.config.base_url}. Hãy mở Ollama hoặc đổi provider trong Setup."
            )
        if provider == "ollama_cloud":
            return (
                "Mình chưa gọi được Ollama Cloud. Hãy kiểm tra API key, base URL và model."
            )
        if provider == "openai":
            return (
                "Mình chưa gọi được OpenAI. Hãy kiểm tra API key, base URL và model."
            )
        return "Mình chưa kết nối được với dịch vụ AI. Hãy kiểm tra cấu hình trong Setup."