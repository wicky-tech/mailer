"""Google Form webhook ingestion for AeroMail Core.

Provides a FastAPI application with a /api/ingest/google-form endpoint that
validates, normalizes, and persists inbound Google Form leads into the
existing SQLite pipeline.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr

from .config import LOGGER
from .database import init_db
from .ingestion import ingest_lead


class GoogleFormPayload(BaseModel):
    """Incoming Google Form webhook payload."""

    email: EmailStr
    first_name: Optional[str] = None
    creator_id: str


class SubscriberRecord(BaseModel):
    """Normalized subscriber object ready for the pipeline."""

    email: str
    first_name: Optional[str] = None
    creator_id: str
    source: str = "google_form"
    timestamp: str


app = FastAPI(title="AeroMail Core Webhooks")


@app.on_event("startup")
async def on_startup() -> None:
    """Ensure the database exists before serving requests."""
    init_db()


def _normalize_subscriber(
    email: str,
    first_name: Optional[str],
    creator_id: str,
) -> SubscriberRecord:
    """Normalize raw form input into a standard subscriber object."""
    return SubscriberRecord(
        email=email.strip().lower(),
        first_name=(first_name or "").strip() or None,
        creator_id=creator_id.strip(),
        source="google_form",
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


@app.post("/api/ingest/google-form")
async def ingest_google_form(payload: GoogleFormPayload):
    """Ingest a lead from a Google Form webhook.

    Returns 200 on success, 400 on ingestion failure, and 422 on Pydantic
    validation errors (handled automatically by FastAPI).
    """
    try:
        subscriber = _normalize_subscriber(
            payload.email,
            payload.first_name,
            payload.creator_id,
        )

        result = ingest_lead(
            name=subscriber.first_name or "Unknown",
            email=subscriber.email,
            skip_mx=True,
        )

        if result.status == "duplicate":
            return {
                "status": "duplicate",
                "message": "Lead already exists",
                "subscriber": subscriber.model_dump(),
            }

        if result.status != "ingested":
            raise HTTPException(
                status_code=400,
                detail=f"Ingestion failed: {result.reason}",
            )

        LOGGER.info("Google Form lead ingested: %s", subscriber.email)
        return {
            "status": "success",
            "message": "Lead ingested successfully",
            "lead_id": result.lead_id,
            "subscriber": subscriber.model_dump(),
        }

    except HTTPException:
        raise
    except Exception as exc:
        LOGGER.error("Unexpected error ingesting Google Form lead: %s", exc)
        raise HTTPException(status_code=400, detail=str(exc))
