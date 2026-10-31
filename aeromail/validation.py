"""DNS / MX record validation for AeroMail Core.

Verifies that an email domain has resolvable MX records before accepting a lead.
All DNS errors are swallowed so the pipeline never crashes on bad data.
"""

from __future__ import annotations

import logging

import dns.resolver

from .config import LOGGER, DEFAULT_MX_TIMEOUT


def check_mx_records(domain: str, timeout: float = DEFAULT_MX_TIMEOUT) -> bool:
    """Verify that a domain has resolvable MX records.

    Returns True when at least one MX record is resolvable, False otherwise.
    All DNS errors are swallowed so the pipeline never crashes on bad data.
    """
    if not domain:
        return False
    try:
        answers = dns.resolver.resolve(domain, "MX", lifetime=timeout)
        return bool(list(answers))
    except (
        dns.resolver.NoAnswer,
        dns.resolver.NXDOMAIN,
        dns.resolver.NoNameservers,
        dns.resolver.Timeout,
        dns.exception.DNSException,
        OSError,
        ValueError,
    ) as exc:
        LOGGER.debug("MX check failed for %s: %s", domain, exc)
        return False
