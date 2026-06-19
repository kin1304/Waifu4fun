from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from datetime import datetime, timezone


@dataclass(slots=True)
class ProfileFact:
    category: str
    value: str


class CharacterMemory:
    def __init__(self, log_path: str | Path = "data/yuki_memory.log") -> None:
        self.path = Path(log_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def remember_fact(self, category: str, value: str) -> None:
        timestamp = datetime.now(timezone.utc).isoformat()
        line = f"{timestamp}\t{category}\t{value}\n"
        with self.path.open("a", encoding="utf-8") as file_handle:
            file_handle.write(line)

    def profile_summary(self) -> str:
        facts = self._load_latest_facts()
        if not facts:
            return ""

        return ", ".join(f"{category}: {value}" for category, value in facts.items())

    def _load_latest_facts(self) -> dict[str, str]:
        if not self.path.exists():
            return {}

        facts: dict[str, str] = {}
        with self.path.open("r", encoding="utf-8") as file_handle:
            for raw_line in file_handle:
                line = raw_line.rstrip("\n")
                if not line:
                    continue

                parts = line.split("\t", 2)
                if len(parts) != 3:
                    continue

                _, category, value = parts
                facts[category] = value

        return facts