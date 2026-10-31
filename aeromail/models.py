"""Data models and schemas for AeroMail Core.

Contains Pydantic v2 validation models and result dataclasses used across
the ingestion pipeline.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from pydantic import BaseModel, EmailStr, ValidationError, field_validator


class LeadInput(BaseModel):
    """Validated lead payload for ingestion into the CRM."""

    name: str
    email: EmailStr

    @field_validator("name")
    @classmethod
    def _sanitize_name(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("name must not be empty")
        return cleaned

    @field_validator("email")
    @classmethod
    def _normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()


@dataclass(frozen=True)
class IngestResult:
    """Outcome of a lead ingestion attempt."""

    status: str  # ingested | duplicate | rejected | error
    reason: Optional[str] = None
    lead_id: Optional[int] = None
    email: Optional[str] = None
    name: Optional[str] = None
