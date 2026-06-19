from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os

from app.database.sqlite import SQLiteDatabase


@dataclass(slots=True)
class ProfileFact:
    category: str
    value: str


class CharacterMemory:
    def __init__(self, db_path: str | Path | None = None) -> None:
        if db_path is None:
            db_path = os.environ.get("YUKI_DB_PATH", "data/yuki.db")
        self.db = SQLiteDatabase(db_path)
        self.db.initialize()

    def remember_fact(self, category: str, value: str) -> None:
        self.db.execute(
            """
            INSERT INTO profile_facts(category, value)
            VALUES (?, ?)
            ON CONFLICT(category) DO UPDATE SET value = excluded.value
            """,
            (category, value),
        )

    def profile_summary(self) -> str:
        rows = self.db.fetchall(
            "SELECT category, value FROM profile_facts ORDER BY category"
        )
        if not rows:
            return ""
        return ", ".join(f"{row['category']}: {row['value']}" for row in rows)