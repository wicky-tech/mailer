"""AeroMail Core package public API."""

from .cli import main, build_parser
from .config import DB_PATH, __version__, setup_logging
from .database import init_db, connect
from .ingestion import ingest_lead
from .models import LeadInput, IngestResult
from .outreach import generate_outreach_copy
from .validation import check_mx_records

__all__ = [
    "__version__",
    "DB_PATH",
    "setup_logging",
    "init_db",
    "connect",
    "ingest_lead",
    "LeadInput",
    "IngestResult",
    "generate_outreach_copy",
    "check_mx_records",
    "main",
    "build_parser",
]
