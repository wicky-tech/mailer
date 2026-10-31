"""AeroMail Core package configuration and constants."""

from __future__ import annotations

import logging
import os

try:
    from dotenv import load_dotenv

    load_dotenv()  # Load variables from .env file if present
except ImportError:  # pragma: no cover - dotenv is optional
    pass

__version__ = "0.1.0"

DB_PATH = os.environ.get("DB_PATH", "mvp_crm.db")
DEFAULT_MX_TIMEOUT = float(os.environ.get("MX_TIMEOUT", "5.0"))
DEFAULT_CONTACT_STATUS = "active"

LOG_LEVEL_NAME = os.environ.get("LOG_LEVEL", "INFO").upper()
LOG_LEVEL = getattr(logging, LOG_LEVEL_NAME, logging.INFO)

SKIP_MX_DEFAULT = os.environ.get("SKIP_MX", "false").lower() == "true"

# AI / GenAI
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")

# Email Providers (future SMTP / Transactional API hooks)
RESEND_API_KEY = os.environ.get("RESEND_API_KEY")
POSTMARK_API_KEY = os.environ.get("POSTMARK_API_KEY")
DEFAULT_FROM_EMAIL = os.environ.get("DEFAULT_FROM_EMAIL", "noreply@your-domain.com")

LOGGER = logging.getLogger("aeromail")


def setup_logging(level: int = LOG_LEVEL) -> None:
    """Configure structured logging for the AeroMail package."""
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
