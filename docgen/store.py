import sqlite3
import json
import os
from datetime import datetime
from .models import DocResult


class DocStore:
    def __init__(self, db_path: str = "./data/docs.db"):
        os.makedirs(os.path.dirname(db_path) or ".", exist_ok=True)
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self._init()

    def _init(self):
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS docs (
                id TEXT PRIMARY KEY, project_path TEXT, items TEXT,
                entities_scanned INTEGER, files_generated INTEGER,
                total_tokens INTEGER, execution_time REAL, created_at TEXT
            );
        """)
        self.conn.commit()

    def save_result(self, r: DocResult):
        self.conn.execute(
            "INSERT OR REPLACE INTO docs VALUES (?,?,?,?,?,?,?,?)",
            (r.id, r.project_path,
             json.dumps([i.model_dump() for i in r.items], default=str),
             r.entities_scanned, r.files_generated, r.total_tokens,
             r.execution_time, r.created_at.isoformat()),
        )
        self.conn.commit()

    def get_stats(self):
        row = self.conn.execute(
            "SELECT COUNT(*) as total, SUM(total_tokens) as tokens FROM docs"
        ).fetchone()
        return {"total_generations": row["total"] or 0, "total_tokens": row["tokens"] or 0}

    def close(self):
        self.conn.close()
