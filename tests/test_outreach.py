"""Tests for AeroMail Core outreach copy generation."""

from aeromail.outreach import generate_outreach_copy


def test_generate_outreach_copy_contains_name():
    copy = generate_outreach_copy("Jane Doe")
    assert "Jane Doe" in copy


def test_generate_outreach_copy_contains_signoff():
    copy = generate_outreach_copy("Jane Doe")
    assert "Best regards" in copy
