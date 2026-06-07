from __future__ import annotations

import json
import sqlite3
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.models.schemas import AnalysisReport


@dataclass
class StoredChat:
    id: str
    created_at: str
    domain: str | None
    source_type: str
    input_text: str
    uploaded_files: list[str]
    report: dict[str, Any]


class ChatStore:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _ensure_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS chats (
                    id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    domain TEXT,
                    source_type TEXT NOT NULL,
                    input_text TEXT NOT NULL,
                    uploaded_files_json TEXT NOT NULL,
                    report_json TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def create_chat(
        self,
        *,
        domain: str | None,
        source_type: str,
        input_text: str,
        uploaded_files: list[str],
        report: AnalysisReport,
    ) -> str:
        return self.upsert_chat(
            chat_id=None,
            domain=domain,
            source_type=source_type,
            input_text=input_text,
            uploaded_files=uploaded_files,
            report=report,
        )

    def upsert_chat(
        self,
        *,
        chat_id: str | None,
        domain: str | None,
        source_type: str,
        input_text: str,
        uploaded_files: list[str],
        report: AnalysisReport,
    ) -> str:
        chat_id = chat_id or str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()
        report_json = json.dumps(report.model_dump(), ensure_ascii=True)
        uploads_json = json.dumps(uploaded_files, ensure_ascii=True)

        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO chats (id, created_at, domain, source_type, input_text, uploaded_files_json, report_json)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (chat_id, created_at, domain, source_type, input_text, uploads_json, report_json),
            )
            conn.commit()
        return chat_id

    def list_chats(self, limit: int = 20) -> list[StoredChat]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, created_at, domain, source_type, input_text, uploaded_files_json, report_json
                FROM chats
                ORDER BY datetime(created_at) DESC
                LIMIT ?
                """,
                (max(1, min(limit, 100)),),
            ).fetchall()

        return [self._row_to_chat(row) for row in rows]

    def get_chat(self, chat_id: str) -> StoredChat | None:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT id, created_at, domain, source_type, input_text, uploaded_files_json, report_json
                FROM chats
                WHERE id = ?
                """,
                (chat_id,),
            ).fetchone()

        return self._row_to_chat(row) if row else None

    def delete_chat(self, chat_id: str) -> bool:
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM chats WHERE id = ?", (chat_id,))
            conn.commit()
        return cursor.rowcount > 0

    def clear(self) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM chats")
            conn.commit()

    def _row_to_chat(self, row: sqlite3.Row) -> StoredChat:
        return StoredChat(
            id=str(row["id"]),
            created_at=str(row["created_at"]),
            domain=str(row["domain"]) if row["domain"] is not None else None,
            source_type=str(row["source_type"]),
            input_text=str(row["input_text"]),
            uploaded_files=list(json.loads(str(row["uploaded_files_json"]))),
            report=dict(json.loads(str(row["report_json"]))),
        )
