"""SQLite persistence for analyses."""
from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from .schemas import AnalysisRecord, FoodAnalysis

FIELDS = [
    "food_name_th", "food_name_en", "confidence", "portion_description_th",
    "portion_grams", "calories_kcal", "protein_g", "carbs_g", "fat_g",
]

SCHEMA = """
CREATE TABLE IF NOT EXISTS analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    saved INTEGER NOT NULL DEFAULT 0,
    image_filename TEXT NOT NULL,
    food_name_th TEXT NOT NULL,
    food_name_en TEXT NOT NULL,
    confidence REAL NOT NULL,
    portion_description_th TEXT NOT NULL,
    portion_grams INTEGER NOT NULL,
    calories_kcal REAL NOT NULL,
    protein_g REAL NOT NULL,
    carbs_g REAL NOT NULL,
    fat_g REAL NOT NULL
)
"""


def _iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat()


def _to_record(row: sqlite3.Row) -> AnalysisRecord:
    return AnalysisRecord(
        id=row["id"],
        created_at=datetime.fromisoformat(row["created_at"]),
        saved=bool(row["saved"]),
        image_url=f"/api/images/{row['id']}",
        **{f: row[f] for f in FIELDS},
    )


class Repository:
    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)
        self._run(SCHEMA)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _run(self, sql: str, params: tuple = ()) -> list[sqlite3.Row]:
        with closing(self._connect()) as conn, conn:
            return conn.execute(sql, params).fetchall()

    def insert(self, a: FoodAnalysis, image_filename: str, now: datetime | None = None) -> int:
        now = now or datetime.now(timezone.utc)
        cols = ["created_at", "image_filename", *FIELDS]
        values = (_iso(now), image_filename, *(getattr(a, f) for f in FIELDS))
        with closing(self._connect()) as conn, conn:
            cur = conn.execute(
                f"INSERT INTO analyses ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})",
                values,
            )
            return cur.lastrowid

    def get(self, id: int) -> AnalysisRecord | None:
        rows = self._run("SELECT * FROM analyses WHERE id = ?", (id,))
        return _to_record(rows[0]) if rows else None

    def mark_saved(self, id: int) -> AnalysisRecord | None:
        self._run("UPDATE analyses SET saved = 1 WHERE id = ?", (id,))
        return self.get(id)

    def list_saved(self, limit: int | None = None) -> list[AnalysisRecord]:
        sql = "SELECT * FROM analyses WHERE saved = 1 ORDER BY created_at DESC, id DESC"
        params: tuple = ()
        if limit is not None:
            sql += " LIMIT ?"
            params = (limit,)
        return [_to_record(r) for r in self._run(sql, params)]

    def image_filename(self, id: int) -> str | None:
        rows = self._run("SELECT image_filename FROM analyses WHERE id = ?", (id,))
        return rows[0]["image_filename"] if rows else None

    def delete(self, id: int) -> str | None:
        filename = self.image_filename(id)
        if filename is not None:
            self._run("DELETE FROM analyses WHERE id = ?", (id,))
        return filename

    def purge_unsaved(self, older_than: datetime) -> list[str]:
        cutoff = _iso(older_than)
        rows = self._run(
            "SELECT image_filename FROM analyses WHERE saved = 0 AND created_at < ?", (cutoff,)
        )
        self._run("DELETE FROM analyses WHERE saved = 0 AND created_at < ?", (cutoff,))
        return [r["image_filename"] for r in rows]
