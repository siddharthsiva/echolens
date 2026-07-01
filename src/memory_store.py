from __future__ import annotations

import re
import sqlite3
from pathlib import Path


class MemoryStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                person_name TEXT,
                source TEXT NOT NULL,
                text TEXT NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        self.conn.execute(
            """
            CREATE VIRTUAL TABLE IF NOT EXISTS events_fts
            USING fts5(text, person_name, content='events', content_rowid='id')
            """
        )
        self.conn.execute(
            """
            CREATE TRIGGER IF NOT EXISTS events_ai AFTER INSERT ON events BEGIN
                INSERT INTO events_fts(rowid, text, person_name)
                VALUES (new.id, new.text, coalesce(new.person_name, ''));
            END
            """
        )
        self.conn.execute(
            """
            CREATE TRIGGER IF NOT EXISTS events_ad AFTER DELETE ON events BEGIN
                INSERT INTO events_fts(events_fts, rowid, text, person_name)
                VALUES ('delete', old.id, old.text, coalesce(old.person_name, ''));
            END
            """
        )
        self.conn.execute(
            """
            CREATE TRIGGER IF NOT EXISTS events_au AFTER UPDATE ON events BEGIN
                INSERT INTO events_fts(events_fts, rowid, text, person_name)
                VALUES ('delete', old.id, old.text, coalesce(old.person_name, ''));
                INSERT INTO events_fts(rowid, text, person_name)
                VALUES (new.id, new.text, coalesce(new.person_name, ''));
            END
            """
        )
        self.conn.commit()

    def add_event(self, text: str, source: str, person_name: str | None = None) -> None:
        self.conn.execute(
            "INSERT INTO events(person_name, source, text) VALUES (?, ?, ?)",
            (person_name, source, text.strip()),
        )
        self.conn.commit()

    def retrieve_context(
        self,
        person_name: str | None,
        query_text: str,
        limit: int = 3,
    ) -> list[str]:
        fts_query = self._build_fts_query(query_text, person_name)

        if not fts_query:
            rows = self.conn.execute(
                """
                SELECT text
                FROM events
                WHERE (? IS NULL OR person_name = ?)
                ORDER BY id DESC
                LIMIT ?
                """,
                (person_name, person_name, limit),
            ).fetchall()
            return [str(r["text"]) for r in rows]

        rows = self.conn.execute(
            """
            SELECT e.text
            FROM events_fts f
            JOIN events e ON e.id = f.rowid
            WHERE events_fts MATCH ?
            ORDER BY bm25(events_fts)
            LIMIT ?
            """,
            (fts_query, limit),
        ).fetchall()
        return [str(r["text"]) for r in rows]

    @staticmethod
    def _build_fts_query(text: str, person_name: str | None) -> str:
        tokens = re.findall(r"[A-Za-z0-9_]+", text.lower())
        core = " ".join(tokens[:8])

        if person_name:
            p = re.findall(r"[A-Za-z0-9_]+", person_name.lower())
            person = " ".join(p)
            if core:
                return f"person_name:{person} OR {core}"
            return f"person_name:{person}"

        return core

    def close(self) -> None:
        self.conn.close()
