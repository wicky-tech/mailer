"""AeroMail Core MVP - executable entry point.

Delegates to the aeromail.cli module for command-line dispatch.
"""

from __future__ import annotations

import sys

from aeromail.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
