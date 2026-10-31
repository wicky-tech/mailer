"""Database layer for AeroMail Core.

Handles SQLite initialization and connection management for the contacts table.
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from typing import Iterator

from .config import DB_PATH, LOGGER


def init_db(db_path: str = DB_PATH) -> None:
    """Create the SQLite database and contacts table if they do not exist."""
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'active',
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()
        LOGGER.info("Database initialized at %s", db_path)
    except sqlite3.DatabaseError as exc:
        LOGGER.error("Failed to initialize database: %s", exc)
        raise RuntimeError(f"Failed to initialize database: {exc}") from exc
    finally:
        conn.close()


@contextmanager
def connect(db_path: str = DB_PATH) -> Iterator[sqlite3.Connection]:
    """Context manager yielding a SQLite connection and ensuring it is closed."""
    conn = sqlite3.connect(db_path)
    try:
        yield conn
    finally:
        conn.close()
