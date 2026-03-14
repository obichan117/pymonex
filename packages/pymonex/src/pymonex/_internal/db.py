"""SQLite cache for JSONP responses with ETag-based change detection.

Stores raw JSON responses keyed by (code, endpoint) alongside the HTTP ETag.
On subsequent fetches, sends If-None-Match to get 304 (no transfer) if unchanged.
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

_DEFAULT_DB_PATH = Path.home() / ".cache" / "pymonex" / "scouter.db"

_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS jsonp_cache (
    code       TEXT NOT NULL,
    endpoint   TEXT NOT NULL,
    etag       TEXT,
    data       TEXT NOT NULL,
    fetched_at TEXT NOT NULL,
    PRIMARY KEY (code, endpoint)
);

CREATE TABLE IF NOT EXISTS meta (
    key   TEXT PRIMARY KEY,
    value TEXT
);
"""


def _get_connection(db_path: Path, *, readonly: bool = True) -> sqlite3.Connection:
    """Open SQLite connection. Read-only by default."""
    if readonly:
        if not db_path.is_file():
            raise FileNotFoundError(db_path)
        uri = f"file:{db_path}?mode=ro"
        conn = sqlite3.connect(uri, uri=True)
    else:
        db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def _ensure_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(_SCHEMA_SQL)


@dataclass
class CacheEntry:
    """A cached JSONP response."""
    code: str
    endpoint: str
    etag: str | None
    data: dict[str, Any] | list
    fetched_at: str


class ScouterCache:
    """SQLite-backed cache for JSONP data with ETag support."""

    def __init__(self, db_path: Path = _DEFAULT_DB_PATH) -> None:
        self._db_path = db_path
        self._initialized = False

    def _init_db(self) -> None:
        if self._initialized:
            return
        conn = _get_connection(self._db_path, readonly=False)
        try:
            _ensure_schema(conn)
            conn.commit()
        finally:
            conn.close()
        self._initialized = True

    def read(self, code: str, endpoint: str) -> CacheEntry | None:
        """Read a cached entry. Returns None if not found."""
        try:
            conn = _get_connection(self._db_path, readonly=True)
        except FileNotFoundError:
            return None

        try:
            row = conn.execute(
                "SELECT code, endpoint, etag, data, fetched_at "
                "FROM jsonp_cache WHERE code = ? AND endpoint = ?",
                (code, endpoint),
            ).fetchone()

            if row is None:
                return None

            return CacheEntry(
                code=row["code"],
                endpoint=row["endpoint"],
                etag=row["etag"],
                data=json.loads(row["data"]),
                fetched_at=row["fetched_at"],
            )
        finally:
            conn.close()

    def write(self, code: str, endpoint: str, data: Any, etag: str | None) -> None:
        """Write or update a cache entry."""
        self._init_db()
        conn = _get_connection(self._db_path, readonly=False)
        try:
            now = datetime.now(timezone.utc).isoformat()
            conn.execute(
                "INSERT OR REPLACE INTO jsonp_cache (code, endpoint, etag, data, fetched_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (code, endpoint, etag, json.dumps(data, ensure_ascii=False), now),
            )
            conn.commit()
        finally:
            conn.close()

    def clear(self, code: str | None = None) -> None:
        """Clear cache entries. If code is given, clear only that stock."""
        self._init_db()
        conn = _get_connection(self._db_path, readonly=False)
        try:
            if code:
                conn.execute("DELETE FROM jsonp_cache WHERE code = ?", (code,))
            else:
                conn.execute("DELETE FROM jsonp_cache")
            conn.commit()
        finally:
            conn.close()

    @property
    def db_path(self) -> Path:
        return self._db_path
