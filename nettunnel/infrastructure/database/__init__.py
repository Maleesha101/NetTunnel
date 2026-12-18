"""SQLite database layer for NetTunnel.

Provides base classes and reusable helper functions so that
provider_service, package_service, profile_service, and connection
state share a single consistent DB connection pattern.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager, suppress
from pathlib import Path


class DatabaseConnectionError(RuntimeError):
    """Raised when the database cannot be opened or initialized."""


class BaseDB:
    """Base class that owns a single SQLite file per feature/component."""

    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        db_file = Path(db_path)
        db_file.parent.mkdir(parents=True, exist_ok=True)
        self._conn: sqlite3.Connection | None = None

    @contextmanager
    def _connection(self) -> sqlite3.Connection:
        """Yield an open SQLite connection, auto-opening/closing if needed."""
        if self._conn is None:
            try:
                self._conn = sqlite3.connect(self.db_path)
            except sqlite3.Error as exc:
                raise DatabaseConnectionError(
                    f"cannot open database at {self.db_path!r}: {exc}"
                ) from exc
        try:
            yield self._conn
        except sqlite3.Error:
            self._conn = None
            raise


    def close(self) -> None:
        if self._conn is not None:
            with suppress(sqlite3.Error):
                self._conn.close()
            self._conn = None

    def execute(self, sql: str, params: tuple = ()) -> sqlite3.Cursor:
        """Execute a SQL statement and return the cursor."""
        with self._connection() as conn:
            cur = conn.execute(sql, params)
            conn.commit()
            return cur

    def fetchone(self, sql: str, params: tuple = ()) -> sqlite3.Row | None:
        with self._connection() as conn:
            cur = conn.execute(sql, params)
            return cur.fetchone()

    def fetchall(self, sql: str, params: tuple = ()) -> list[sqlite3.Row]:
        with self._connection() as conn:
            cur = conn.execute(sql, params)
            return cur.fetchall()


def init_db(db_path: str, schema_sql: str) -> None:
    """Initialize a database file with the given schema SQL."""
    import sqlite3
    from pathlib import Path
    db_file = Path(db_path)
    db_file.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_file))
    try:
        conn.executescript(schema_sql)
    finally:
        conn.close()


SQLITE_SCHEMA_PROVIDERS = """
CREATE TABLE IF NOT EXISTS providers (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    country TEXT NOT NULL,
    website TEXT,
    support_url TEXT,
    notes TEXT,
    last_reviewed TEXT
);
"""

SQLITE_SCHEMA_PACKAGES = """
CREATE TABLE IF NOT EXISTS packages (
    id TEXT PRIMARY KEY,
    provider_id TEXT NOT NULL,
    name TEXT NOT NULL,
    price REAL,
    currency TEXT DEFAULT 'LKR',
    quota REAL,
    quota_unit TEXT DEFAULT 'GB',
    validity TEXT,
    included_apps TEXT,
    fair_use_policy TEXT,
    terms_url TEXT,
    source_url TEXT,
    source_checked_at TEXT,
    notes TEXT,
    active INTEGER DEFAULT 1
);
"""

SQLITE_SCHEMA_PROFILES = """
CREATE TABLE IF NOT EXISTS profiles (
    id TEXT PRIMARY KEY,
    engine TEXT NOT NULL,
    protocol TEXT NOT NULL,
    server TEXT NOT NULL,
    port INTEGER NOT NULL,
    users TEXT,
    network_config TEXT,
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);
"""

SQLITE_SCHEMA_SESSIONS = """
CREATE TABLE IF NOT EXISTS connection_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    profile_id TEXT,
    engine TEXT,
    mode TEXT,
    started_at TEXT DEFAULT (datetime('now')),
    stopped_at TEXT,
    status TEXT,
    notes TEXT,
    FOREIGN KEY (profile_id) REFERENCES profiles(id)
);
"""
