"""Tests for AeroMail Core database layer."""

import os
import sqlite3
import tempfile

import pytest

from aeromail.database import init_db, connect


@pytest.fixture
def temp_db():
    """Provide a temporary SQLite database path for isolated tests."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    yield path
    os.unlink(path)


def test_init_db_creates_table(temp_db):
    init_db(db_path=temp_db)
    conn = sqlite3.connect(temp_db)
    try:
        rows = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='contacts'"
        ).fetchall()
        assert len(rows) == 1
    finally:
        conn.close()


def test_connect_context_manager(temp_db):
    init_db(db_path=temp_db)
    with connect(db_path=temp_db) as conn:
        cur = conn.execute("SELECT count(*) FROM contacts")
        assert cur.fetchone()[0] == 0
