"""Local scan history. Only the hostname is stored, never the full URL."""
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

LIMIT = 10


class History:
    def __init__(self, path):
        self.path = str(path)
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self._run("CREATE TABLE IF NOT EXISTS scans (id INTEGER PRIMARY KEY, "
                  "scanned_at TEXT, host TEXT, risk_level TEXT, score REAL)")

    def _run(self, sql, values=()):
        # closing() releases the file; the inner "with" commits the change.
        with closing(sqlite3.connect(self.path)) as connection, connection:
            return connection.execute(sql, values).fetchall()

    def add(self, host, risk_level, score):
        self._run("INSERT INTO scans (scanned_at, host, risk_level, score) VALUES (?, ?, ?, ?)",
                  (datetime.now().isoformat(sep=" ", timespec="seconds"),
                   host, risk_level, score))

    def recent(self):
        rows = self._run("SELECT scanned_at, host, risk_level, score FROM scans "
                         "ORDER BY id DESC LIMIT ?", (LIMIT,))
        return [dict(zip(("scanned_at", "host", "risk_level", "score"), row)) for row in rows]

    def clear(self):
        self._run("DELETE FROM scans")
