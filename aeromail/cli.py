"""Command-line interface for AeroMail Core.

Parses arguments and dispatches to database initialization, lead ingestion,
and outreach copy generation subcommands.
"""

from __future__ import annotations

import argparse
import logging
import sys
from typing import Optional, Sequence

from .config import DB_PATH, __version__, setup_logging
from .database import init_db
from .ingestion import ingest_lead
from .outreach import generate_outreach_copy
from .ai import generate_gemini_outreach
from .webhooks import app as webhook_app

LOGGER = logging.getLogger("aeromail.cli")


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="aeromail",
        description="AeroMail Core MVP - local CRM and email outreach engine",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    parser.add_argument(
        "--db", default=DB_PATH, help=f"Path to SQLite database (default: {DB_PATH})"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    ingest_p = sub.add_parser("ingest", help="Ingest a single lead")
    ingest_p.add_argument("name", help="Lead full name")
    ingest_p.add_argument("email", help="Lead email address")
    ingest_p.add_argument(
        "--no-mx", action="store_true", help="Skip MX record validation"
    )

    sub.add_parser("init-db", help="Initialize the SQLite database")

    copy_p = sub.add_parser("copy", help="Generate outreach copy for a name")
    copy_p.add_argument("name", help="Lead full name")
    copy_p.add_argument(
        "--industry", default="Tech", help="Lead industry for AI copy (default: Tech)"
    )
    copy_p.add_argument(
        "--ai", action="store_true", help="Use Gemini AI for copy generation"
    )

    serve_p = sub.add_parser("serve", help="Run the FastAPI webhook server")
    serve_p.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    serve_p.add_argument("--port", type=int, default=8000, help="Bind port (default: 8000)")
    serve_p.add_argument("--reload", action="store_true", help="Enable auto-reload")

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    """CLI entry point. Returns a process exit code."""
    setup_logging()
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "init-db":
        try:
            init_db(db_path=args.db)
        except RuntimeError:
            return 1
        return 0

    if args.command == "ingest":
        result = ingest_lead(
            args.name,
            args.email,
            db_path=args.db,
            mx_timeout=0.0 if args.no_mx else 5.0,
            skip_mx=args.no_mx,
        )
        print(
            f"{result.status.upper()}: "
            f"{result.reason or f'lead_id={result.lead_id} email={result.email}'}"
        )
        if result.status == "ingested" and result.name:
            print("\n--- Static Outreach Copy ---")
            print(generate_outreach_copy(result.name))
            print("\n--- AI-Enhanced Outreach Preview ---")
            print(generate_gemini_outreach(result.name))
        return 0 if result.status == "ingested" else 1

    if args.command == "copy":
        if args.ai:
            print(generate_gemini_outreach(args.name, industry=args.industry))
        else:
            print(generate_outreach_copy(args.name))
        return 0

    if args.command == "serve":
        import uvicorn

        LOGGER.info("Starting AeroMail webhook server on %s:%s", args.host, args.port)
        uvicorn.run(
            webhook_app,
            host=args.host,
            port=args.port,
            reload=args.reload,
        )
        return 0

    parser.print_help()
    return 1
