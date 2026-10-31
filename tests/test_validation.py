"""Tests for AeroMail Core DNS/MX validation."""

from aeromail.validation import check_mx_records


def test_check_mx_records_invalid_domain():
    assert check_mx_records("this-domain-definitely-does-not-exist-12345.com") is False


def test_check_mx_records_empty_domain():
    assert check_mx_records("") is False
