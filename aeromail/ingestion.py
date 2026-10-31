"""Lead ingestion pipeline for AeroMail Core.

Orchestrates validation, MX checking, deduplication, and persistence of
a single lead into SQLite.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone

from .config import LOGGER, SKIP_MX_DEFAULT
from .database import connect
from .models import IngestResult, LeadInput
from .validation import check_mx_records


def ingest_lead(
    name: str,
    email: str,
    db_path: str = "mvp_crm.db",
    mx_timeout: float = 5.0,
    skip_mx: bool = SKIP_MX_DEFAULT,
) -> IngestResult:
    """Validate, normalize, deduplicate, and persist a lead.

    Returns an IngestResult describing the outcome.
    """
    try:
        lead = LeadInput(name=name, email=email)
    except Exception as exc:
        LOGGER.warning("Validation rejected lead %s <%s>: %s", name, email, exc)
        return IngestResult(status="rejected", reason=f"validation failed: {exc}")

    domain = lead.email.split("@")[-1] if "@" in lead.email else ""
    if not skip_mx and (not domain or not check_mx_records(domain, timeout=mx_timeout)):
        LOGGER.warning("No MX records for domain %s; rejecting %s", domain, lead.email)
        return IngestResult(
            status="rejected",
            reason=f"no valid MX records for domain: {domain or 'unknown'}",
        )

    now = datetime.now(timezone.utc).isoformat()
    try:
        with connect(db_path) as conn:
            cursor = conn.execute(
                "INSERT INTO contacts (email, name, status, created_at) VALUES (?, ?, ?, ?)",
                (lead.email, lead.name, "active", now),
            )
            conn.commit()
            lead_id = cursor.lastrowid
            LOGGER.info("Ingested lead id=%s email=%s", lead_id, lead.email)
            return IngestResult(
                status="ingested",
                lead_id=lead_id,
                email=lead.email,
                name=lead.name,
            )
    except sqlite3.IntegrityError as exc:
        LOGGER.info("Duplicate lead rejected: %s", lead.email)
        return IngestResult(
            status="duplicate", reason=f"email already exists: {lead.email}"
        )
    except sqlite3.DatabaseError as exc:
        LOGGER.error("Database error ingesting %s: %s", lead.email, exc)
        return IngestResult(status="error", reason=f"database error: {exc}")
