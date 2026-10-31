"""Tests for AeroMail Core models."""

import pytest

from aeromail.models import LeadInput, IngestResult


def test_lead_input_normalizes_email():
    lead = LeadInput(name="Jane Doe", email="JANE.DOE@Example.COM")
    assert lead.email == "jane.doe@example.com"
    assert lead.name == "Jane Doe"


def test_lead_input_rejects_empty_name():
    with pytest.raises(Exception):
        LeadInput(name="   ", email="jane@example.com")


def test_lead_input_rejects_invalid_email():
    with pytest.raises(Exception):
        LeadInput(name="Jane", email="not-an-email")


def test_ingest_result_dataclass():
    result = IngestResult(status="ingested", lead_id=1, email="a@b.com", name="A")
    assert result.status == "ingested"
    assert result.lead_id == 1
    assert result.email == "a@b.com"
    assert result.name == "A"


def test_ingest_result_frozen():
    result = IngestResult(status="ingested")
    with pytest.raises(Exception):
        result.status = "duplicate"
