# AeroMail Core

Local, self-hosted automated CRM and email outreach engine. This is the MVP
prototype — a single-file, zero-dependency-beyond-Python starter for contact
ingestion, DNS/MX validation, deduplication, SQLite persistence, and
personalized outreach copy generation.

## Features

- **Contact ingestion** with Pydantic v2 validation
- **DNS/MX verification** via `dnspython` (gracefully degraded on failure)
- **Strict deduplication** on normalized lowercase email
- **SQLite persistence** (stdlib `sqlite3`, `mvp_crm.db`)
- **Personalized outreach copy** generation
- **CLI** (`aeromail init-db`, `aeromail ingest`, `aeromail copy`)
- **Structured logging** and comprehensive error handling
- **Packaged** with `pyproject.toml` and console script entry point

## Project structure

```
aeromail-core/
├── mvp_engine.py              # Entry point. Run this to start the app from the command line.
├── pyproject.toml             # Package settings. Tells Python how to install and run the app.
├── requirements.txt           # List of external libraries needed (pydantic, dnspython, etc.)
├── README.md                  # This file - explains how to use the project.
├── LICENSE                    # MIT License - you are free to use and modify this code.
├── .env.example             # Copy to .env and set your own configuration values.
├── .gitignore               # Tells Git which files to ignore (cache, database, etc.)
├── pytest.ini                 # Test runner settings.
├── aeromail/                  # Main code package (all the working parts)
│   ├── __init__.py            # Makes 'aeromail' a proper Python package and exports key functions.
│   ├── config.py              # Settings used across the app: database path, logging, version number.
│   ├── database.py            # Creates and manages the SQLite database file (mvp_crm.db).
│   ├── models.py              # Data shapes and rules: what a lead looks like, validation results.
│   ├── validation.py          # Checks that an email domain has valid mail servers (MX records).
│   ├── ingestion.py           # Takes in a lead, validates it, checks email, saves to database (no duplicates).
│   ├── outreach.py            # Writes a personalized email message for a lead.
│   └── cli.py                 # Command-line menu: init-db, ingest, copy.
└── tests/                     # Automated tests that check each part works correctly
    ├── test_database.py       # Tests the database creation and connection.
    ├── test_ingestion.py      # Tests lead saving, duplicates, and validation.
    ├── test_models.py         # Tests data shapes and email normalization.
    ├── test_outreach.py       # Tests outreach message generation.
    └── test_validation.py     # Tests domain/MX record checking.
```

## What each file does (plain English)

| File | What it does |
|------|--------------|
| `mvp_engine.py` | The front door. Run this file to use the app from your terminal. |
| `aeromail/config.py` | Holds shared settings like the database filename (`mvp_crm.db`) and logging setup. |
| `aeromail/database.py` | Creates the SQLite database and the `contacts` table where lead info is stored. |
| `aeromail/models.py` | Defines what a "lead" is (name + email) and what the save result looks like. |
| `aeromail/validation.py` | Checks that an email address's domain actually has mail servers (so you don't save bad addresses). |
| `aeromail/ingestion.py` | The main pipeline: cleans the input, verifies the email domain, avoids duplicates, and saves the lead. |
| `aeromail/outreach.py` | Generates a friendly, personalized email message you can send to a lead. |
| `aeromail/cli.py` | The command-line interface. Lets you run `init-db`, `ingest`, `copy`, and `serve` commands. |
| `aeromail/webhooks.py` | FastAPI webhook server with `POST /api/ingest/google-form` for Google Form lead ingestion. |
| `pyproject.toml` | Tells Python how to package and install the app, including the `aeromail` command. |
| `requirements.txt` | Lists all external libraries you need to install before running the app. |
| `tests/test_*.py` | Small scripts that automatically check each part of the app still works after changes. |
| `README.md` | This file - human-readable guide to the project. |
| `LICENSE` | The legal terms (MIT) under which this code is shared. |
| `.env.example` | Template for configuration. Copy to `.env` and set your own values (database path, log level, etc.). The real `.env` is never committed to Git. |
| `.gitignore` | Tells Git to skip files that shouldn't be uploaded (like the database and cache folders). |


## Installation

### From source

```bash
git clone https://github.com/your-org/aeromail-core.git
cd aeromail-core
pip install -r requirements.txt
pip install -e .
```

### With uv (recommended)

```bash
uv sync
uv run aeromail --help
```

## Usage

### Initialize the database

```bash
aeromail init-db
```

### Ingest a lead

```bash
aeromail ingest "Jane Doe" "jane.doe@example.com"
```

Skip MX validation (for offline/testing):

```bash
aeromail ingest "Jane Doe" "jane.doe@example.com" --no-mx
```

### Generate outreach copy

```bash
aeromail copy "Jane Doe"
```

### Run the webhook server

Start the FastAPI server to accept Google Form webhook submissions:

```bash
aeromail serve --host 127.0.0.1 --port 8000
```

The server exposes `POST /api/ingest/google-form`. Example request:

```bash
curl -X POST http://127.0.0.1:8000/api/ingest/google-form \
  -H "Content-Type: application/json" \
  -d '{"email": "jane@example.com", "first_name": "Jane", "creator_id": "creator_123"}'
```

Response (success):

```json
{
  "status": "success",
  "message": "Lead ingested successfully",
  "lead_id": 1,
  "subscriber": {
    "email": "jane@example.com",
    "first_name": "Jane",
    "creator_id": "creator_123",
    "source": "google_form",
    "timestamp": "2026-10-28T12:30:42.698304+00:00"
  }
}
```

Response (duplicate):

```json
{
  "status": "duplicate",
  "message": "Lead already exists",
  "subscriber": { ... }
}
```

Missing or invalid fields return `422` with Pydantic validation details. Ingestion failures return `400`.

### As a library

```python
from mvp_engine import init_db, ingest_lead, generate_outreach_copy

init_db()
result = ingest_lead("Jane Doe", "jane.doe@example.com")
if result.status == "ingested":
    print(generate_outreach_copy(result.name))
```

## Requirements

- Python 3.10+
- `pydantic>=2`
- `dnspython`

Full list in `requirements.txt`.

## Testing

```bash
pip install pytest
pytest
```

## Roadmap (post-MVP)

- FastAPI backend with webhook ingestion and campaign dispatch
- Async SQLAlchemy / SQLite schema (contacts, events, campaigns)
- Simulated SMTP/Transactional API client with rate throttling
- Background worker for COLD-contact flagging (90-day inactivity)
- Resend / Postmark provider hooks

## License

MIT License. See `LICENSE` for details.
