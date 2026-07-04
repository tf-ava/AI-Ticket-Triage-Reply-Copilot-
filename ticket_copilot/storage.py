import sqlite3
from contextlib import contextmanager
from collections.abc import Iterator
from pathlib import Path

from ticket_copilot.models import TicketAnalysis, TicketInput


class TicketStore:
    def __init__(self, path: str | Path = "data/tickets.db"):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_id TEXT NOT NULL, subject TEXT NOT NULL, content TEXT NOT NULL,
                summary TEXT NOT NULL, category TEXT NOT NULL, priority TEXT NOT NULL,
                team TEXT NOT NULL, reply_draft TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )"""
            )

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def save(self, ticket: TicketInput, analysis: TicketAnalysis) -> int:
        values = (
            ticket.ticket_id, ticket.subject, ticket.content, analysis.summary,
            analysis.category, analysis.priority, analysis.team, analysis.reply_draft,
        )
        with self._connect() as connection:
            cursor = connection.execute(
                """INSERT INTO tickets
                (ticket_id, subject, content, summary, category, priority, team, reply_draft)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                values,
            )
            return int(cursor.lastrowid)

    def history(self, limit: int = 100) -> list[dict]:
        with self._connect() as connection:
            rows = connection.execute(
                """SELECT id, ticket_id, subject, summary, category, priority,
                team, reply_draft, created_at FROM tickets ORDER BY id DESC LIMIT ?""",
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]
