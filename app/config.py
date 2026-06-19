from __future__ import annotations

import os
from dataclasses import dataclass, asdict
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = PROJECT_ROOT / ".env"
CONFIG_PATH = Path("data/config.json")


@dataclass(slots=True)
class AppConfig:
    provider: str = "ollama_local"
    base_url: str = "http://localhost:11434"
    api_key: str = ""
    model: str = "qwen3:8b"
    character_image: str = ""
    auto_wander: bool = True
    memory_log_path: str = "data/yuki_memory.log"


def load_env_file() -> None:
    if not ENV_PATH.exists():
        return

    for raw_line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue

        if line.startswith("export "):
            line = line[len("export "):].strip()

        if "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()

        if not key:
            continue

        if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
            value = value[1:-1]

        os.environ.setdefault(key, value)


def _read_env(*names: str, default: str = "") -> str:
    for name in names:
        value = os.environ.get(name, "").strip()
        if value:
            return value
    return default


def load_config() -> AppConfig:
    load_env_file()

    provider = _read_env("YUKI_PROVIDER", default="ollama_local").lower()
    if provider == "ollama":
        provider = "ollama_local"

    api_key = _read_env("YUKI_API_KEY", "OLLAMA_API_KEY")
    auto_wander = _read_env("YUKI_AUTO_WANDER", default="1").lower() in {"1", "true", "yes", "on"}

    return AppConfig(
        provider=provider,
        base_url=_read_env("YUKI_BASE_URL", default="http://localhost:11434"),
        api_key=api_key,
        model=_read_env("YUKI_MODEL", default="qwen3:8b"),
        character_image=_read_env("YUKI_CHARACTER_IMAGE"),
        auto_wander=auto_wander,
        memory_log_path=_read_env("YUKI_MEMORY_LOG_PATH", default="data/yuki_memory.log"),
    )


def save_config(config: AppConfig) -> None:
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(
        json.dumps(asdict(config), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )