import sqlite3
import json
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "codecheckr.db")


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id          TEXT PRIMARY KEY,
            filename    TEXT NOT NULL,
            language    TEXT NOT NULL,
            uploaded_at TEXT NOT NULL,
            metrics     TEXT NOT NULL,
            warnings    TEXT NOT NULL,
            complexity  TEXT NOT NULL,
            score       INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()


class Database:
    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn

    def save_report(self, report: dict):
        conn = self._connect()
        conn.execute(
            "INSERT INTO reports VALUES (?,?,?,?,?,?,?,?)",
            (
                report["id"],
                report["filename"],
                report["language"],
                report["uploaded_at"],
                json.dumps(report["metrics"]),
                json.dumps(report["warnings"]),
                report["complexity"],
                report["score"],
            ),
        )
        conn.commit()
        conn.close()

    def get_report(self, report_id: str) -> dict | None:
        conn = self._connect()
        row = conn.execute("SELECT * FROM reports WHERE id = ?", (report_id,)).fetchone()
        conn.close()
        return self._row_to_dict(row) if row else None

    def get_all_reports(self) -> list[dict]:
        conn = self._connect()
        rows = conn.execute("SELECT * FROM reports ORDER BY uploaded_at DESC").fetchall()
        conn.close()
        return [self._row_to_dict(r) for r in rows]

    def delete_report(self, report_id: str):
        conn = self._connect()
        conn.execute("DELETE FROM reports WHERE id = ?", (report_id,))
        conn.commit()
        conn.close()

    @staticmethod
    def _row_to_dict(row) -> dict:
        return {
            "id": row["id"],
            "filename": row["filename"],
            "language": row["language"],
            "uploaded_at": row["uploaded_at"],
            "metrics": json.loads(row["metrics"]),
            "warnings": json.loads(row["warnings"]),
            "complexity": row["complexity"],
            "score": row["score"],
        }
