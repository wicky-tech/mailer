"""Tests for AeroMail Core lead ingestion pipeline."""

import os
import tempfile

import pytest

from aeromail.database import init_db
from aeromail.ingestion import ingest_lead


@pytest.fixture
def temp_db():
    """Provide a temporary SQLite database path for isolated tests."""
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    yield path
    os.unlink(path)


def test_ingest_lead_success(temp_db):
    init_db(db_path=temp_db)
    result = ingest_lead("Jane Doe", "jane.doe@example.com", db_path=temp_db, skip_mx=True)
    assert result.status == "ingested"
    assert result.lead_id is not None
    assert result.email == "jane.doe@example.com"
    assert result.name == "Jane Doe"


def test_ingest_lead_email_normalized(temp_db):
    init_db(db_path=temp_db)
    result = ingest_lead("Jane Doe", "JANE.DOE@Example.COM", db_path=temp_db, skip_mx=True)
    assert result.status == "ingested"
    assert result.email == "jane.doe@example.com"


def test_ingest_lead_duplicate(temp_db):
    init_db(db_path=temp_db)
    first = ingest_lead("Jane Doe", "jane.doe@example.com", db_path=temp_db, skip_mx=True)
    assert first.status == "ingested"
    second = ingest_lead("Jane Doe", "jane.doe@example.com", db_path=temp_db, skip_mx=True)
    assert second.status == "duplicate"


def test_ingest_lead_invalid_email(temp_db):
    init_db(db_path=temp_db)
    result = ingest_lead("Jane Doe", "not-an-email", db_path=temp_db)
    assert result.status == "rejected"


def test_ingest_lead_empty_name(temp_db):
    init_db(db_path=temp_db)
    result = ingest_lead("   ", "jane.doe@example.com", db_path=temp_db, skip_mx=True)
    assert result.status == "rejected"
