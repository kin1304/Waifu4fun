from __future__ import annotations

import sqlite3
from pathlib import Path


class SQLiteDatabase:
    def __init__(self, db_path: str | Path) -> None:
        self.path = Path(db_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS profile_facts (
                    category TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
                """
            )
            connection.commit()

    def execute(self, query: str, parameters: tuple[object, ...] = ()) -> None:
        with self.connect() as connection:
            connection.execute(query, parameters)
            connection.commit()

    def fetchall(self, query: str, parameters: tuple[object, ...] = ()) -> list[sqlite3.Row]:
        with self.connect() as connection:
            cursor = connection.execute(query, parameters)
            return list(cursor.fetchall())