# SentinelLog

Security Log Analyzer & Mini SIEM

🌐 **Live Demo**: not yet deployed -- see [Installation](#installation) to run it locally in a few minutes.
🎥 **Demo Video**: none yet.
💻 **GitHub**: you're looking at it.

## Overview

SentinelLog is a lightweight, rule-based SIEM-style platform built to
demonstrate the core SOC pipeline end to end:

```text
RAW SECURITY LOG -> PARSER -> NORMALIZATION -> DATABASE
                 -> DETECTION ENGINE -> CORRELATION -> ALERT -> INCIDENT -> INVESTIGATION
```

Feed it a raw SSH auth log line and it comes out normalized, gets scanned by
five independently-testable detection rules, and -- if it's part of a
brute-force-then-success sequence, a multi-account attack, or a web scan --
gets correlated into an incident with a full attack timeline, not left as an
unremarkable row in an events table.

It is explicitly **not** a production SIEM. See [Limitations](#limitations).

## Why I Built This

To demonstrate practical understanding of SOC workflows, log parsing and
normalization, rule-based detection engineering, event correlation, and
incident investigation -- not to build another generic analytics dashboard.
The detection and investigation workflow is the point; see
[`docs/siem-concepts.md`](docs/siem-concepts.md) for the concepts behind it.

## Features

- **Structured log ingestion** (`POST /api/logs`), API-key protected, with
  Pydantic validation.
- **Parsers** for Linux/SSH auth logs, Combined Log Format web access logs,
  and a synthetic firewall format -- raw line in, normalized event out.
- **Five rule-based detections**: brute force, account compromise
  (failures-then-success), multi-account attacks, web scanning, and
  privilege escalation -- see [Detection Rules](#detection-rules).
- **Correlation**: related events are grouped into a single incident instead
  of staying six unrelated alerts.
- **Rule-based, explainable risk scoring** (0-100) -- never called "AI".
- **A full investigation workflow**: incident timeline, linked detection
  rule and condition, evidence, analyst notes, and status changes.
- **IP and user analysis pages**, global search, a detection-rules catalog,
  and a log-sources inventory.
- **Four on-demand demo scenarios** you can trigger from the dashboard and
  watch get detected and correlated in real time.
- **A dark, dense SOC-style dashboard** (Next.js, TypeScript, Tailwind CSS,
  Recharts, Lucide icons).

## Architecture

See [`docs/architecture.md`](docs/architecture.md) for the full pipeline
diagram and a stage-by-stage explanation, and
[`docs/siem-concepts.md`](docs/siem-concepts.md) for definitions (what is a
security event, normalization, correlation, a SIEM, etc).

## Detection Rules

| Rule | Severity | Threshold |
|---|---|---|
| `AUTH-BRUTE-001` Brute Force Detection | HIGH | 5+ failed logins, one IP, 5 min |
| `AUTH-COMP-002` Successful Login After Failed Attempts | HIGH | 5+ failures + a success, same account, 10 min |
| `AUTH-MULTI-003` Multiple Account Authentication Attempts | MEDIUM/HIGH | 5+ (10+ for HIGH) distinct usernames, one IP, 10 min |
| `WEB-SCAN-004` Web Scanning Detection | MEDIUM | 10+ 403/404s across 5+ paths, one IP, 10 min |
| `PRIV-ESC-005` Potential Privilege Escalation | HIGH | First-ever admin action for a username |

Every rule is a deterministic, hand-readable condition -- not a black box.
Full write-up, severity rationale, and example event sequences in
[`docs/detection-rules.md`](docs/detection-rules.md).

## Correlation Logic

A detection finding backed by two or more related events becomes an
**Incident**, not just an alert -- see `correlation/engine.py`. The flagship
case: five failed logins followed by one successful login are six
unremarkable rows in `security_events` on their own, but the
`AUTH-COMP-002` rule's finding groups them into one incident with a full
attack timeline. Rule ordering ensures the richest finding wins when two
rules would otherwise both match the same events (see
`_BRUTE_FORCE_DEFERS_TO` in `correlation/engine.py`, and
`backend/tests/test_correlation.py` for the test that pins this behavior).

## Technology Stack

- **Backend**: Python, FastAPI, Pydantic, SQLAlchemy, Uvicorn
- **Database**: PostgreSQL (Supabase-compatible for a hosted deployment)
- **Frontend**: Next.js (App Router), TypeScript, Tailwind CSS, Recharts, Lucide
- **Hosting** (see [Installation](#installation)): Vercel (frontend),
  Railway/Render/Fly.io (backend), Supabase or any managed Postgres (database)

## Screenshots

| Overview | Incident Investigation |
|---|---|
| ![Overview dashboard](docs/screenshots/overview.png) | ![Incident investigation page](docs/screenshots/incident-detail.png) |

| Raw Log vs. Normalized Event | Detection Rule Detail |
|---|---|
| ![Event detail with raw log](docs/screenshots/event-detail.png) | ![Detection rule detail](docs/screenshots/rule-detail.png) |

## Demo Scenarios

Four predefined, on-demand scenarios (`demo/scenarios.py`), launchable from
the dashboard's "Demo Scenarios" panel or via `POST
/api/demo/scenarios/{id}/run`. Each injects a scripted event sequence,
labeled as a **SIMULATED SECURITY SCENARIO**, and runs detection immediately:

- **Brute Force** -- repeated failed SSH logins against one account from a
  single IP -> `AUTH-BRUTE-001`.
- **Account Compromise** -- failed logins, then a success, then a first-time
  admin action -> `AUTH-COMP-002` (+ `PRIV-ESC-005`).
- **Multi-Account Attack** -- one IP authenticating as many different users
  -> `AUTH-MULTI-003`.
- **Web Scanning** -- repeated 403/404 responses across many paths from one
  IP -> `WEB-SCAN-004`.

The bulk dataset generator (`demo/generator.py`) seeds a coherent baseline
(routine logins/logouts, web traffic, application events) plus repeated
instances of all four scenarios. A real run produced **10,324 events, 120
alerts, and 90 incidents in ~3.5 seconds** against PostgreSQL.

## Installation

Requires Docker, or Python 3.11+, Node.js 20.9+, and a local PostgreSQL
instance.

### Option A: Docker Compose (recommended)

```bash
cp .env.example .env
docker compose up --build
```

This starts PostgreSQL, the FastAPI backend (applying the SQL migration on
boot) at `http://localhost:8000`, and the Next.js frontend at
`http://localhost:3000`. Interactive API docs: `http://localhost:8000/docs`.

The database starts empty. Seed it with the synthetic demo dataset:

```bash
docker compose exec backend python -m demo.generator
```

### Option B: Run locally

```bash
cp .env.example .env
# point DATABASE_URL in .env at a local Postgres instance, then:

cd backend
pip install -r requirements.txt
python -m app.db_init                                   # applies database/migrations/*.sql

cd ..
PYTHONPATH=backend:. python -m demo.generator            # optional: seed synthetic demo data

cd backend
PYTHONPATH=.:.. uvicorn app.main:app --reload            # http://localhost:8000
```

In a second terminal:

```bash
cd frontend
cp .env.example .env.local
npm install
npm run dev                                              # http://localhost:3000
```

`PYTHONPATH` needs to resolve both `app.*` (inside `backend/`) and the
repo-root packages (`parsers`, `detection_engine`, `correlation`, `demo`)
that the backend imports -- see the comment in `backend/pytest.ini` for why.

### Running tests

```bash
cd backend
pip install -r requirements.txt
pytest
```

60 tests covering parsers, each detection rule in isolation, the flagship
correlation case, and the full API surface -- run against an in-memory
SQLite database for speed. The schema is kept portable between SQLite and
Postgres by design (see comments in `backend/app/models/event.py` and
`database/migrations/0001_init.sql`); the full pipeline is also verified
manually end-to-end against real PostgreSQL (see Demo Scenarios above).

### Deploying

- **Frontend -> Vercel**: import the repo, set the project's Root Directory
  to `frontend`, and set `NEXT_PUBLIC_API_URL` to your deployed backend URL.
- **Backend -> Railway / Render / Fly.io**: all three can build
  `backend/Dockerfile` directly (build context = repo root). A
  [`render.yaml`](render.yaml) blueprint is included for Render. Set
  `DATABASE_URL`, `API_SECRET`, and `CORS_ORIGINS` (your Vercel URL) as
  environment variables; the container applies the SQL migration on boot.
- **Database -> Supabase** (or any managed Postgres): copy its connection
  string into `DATABASE_URL`.

## API Documentation

Full interactive docs are served by FastAPI at `/docs` (Swagger UI) and
`/redoc` once the backend is running.

| Method | Path | Description |
|---|---|---|
| GET | `/api/health` | Liveness check |
| GET | `/api/events` | List normalized events (paginated, filterable, sortable) |
| GET | `/api/events/{id}` | Get one normalized event |
| POST | `/api/logs` | Ingest one structured security event (API-key protected) |
| GET | `/api/alerts` | List alerts (filterable by severity/status/source IP) |
| GET | `/api/alerts/{id}` | Get one alert, including its evidence |
| GET | `/api/incidents` | List incidents |
| GET | `/api/incidents/{id}` | Get one incident with its full event timeline |
| PATCH | `/api/incidents/{id}` | Update an incident's status/notes |
| GET | `/api/detection-rules` | List the detection rule catalog |
| GET | `/api/detection-rules/{id}` | Get one rule's description/threshold |
| GET | `/api/ip/{ip}` | IP investigation: volume, auth outcomes, alerts, risk |
| GET | `/api/users/{username}` | User investigation: logins, alerts, timeline |
| GET | `/api/dashboard/summary` | Top-card counts + severity distribution |
| GET | `/api/dashboard/timeline` | Bucketed event counts (1h/6h/24h/7d) |
| GET | `/api/dashboard/top-ips` | Top source IPs by event volume |
| GET | `/api/log-sources` | Log source inventory |
| GET | `/api/search` | Global search across events, alerts, incidents |
| GET | `/api/demo/scenarios` | List the four demo scenarios |
| POST | `/api/demo/scenarios/{id}/run` | Inject and detect one scenario instance |

## Database Schema

See [`database/migrations/0001_init.sql`](database/migrations/0001_init.sql)
for the full DDL.

| Table | Purpose |
|---|---|
| `security_events` | Normalized events -- the output of parsing + normalization |
| `detection_rules` | Catalog of rule-based detections the engine can run |
| `alerts` | Output of the detection engine |
| `incidents` | Correlated groups of alerts/events an analyst investigates |
| `incident_events` | Many-to-many link between incidents and their evidence |
| `log_sources` | Inventory of where events come from |

## Security Considerations

- No secrets are committed; `.env.example` (root and `frontend/`) documents
  every variable a real deployment needs, with placeholder values only.
- Log ingestion (`POST /api/logs`) requires an API key (`X-API-Key` header);
  everything else is intentionally open, matching the "no login" public-demo
  browsing model.
- Database access goes through SQLAlchemy's parameterized query builder --
  no raw string-interpolated SQL.
- CORS origins are explicitly configured via `CORS_ORIGINS`, not wildcarded.
- A simple in-memory rate limiter and a baseline set of security response
  headers are applied to every request (`backend/app/middleware.py`).
- A catch-all exception handler logs unhandled errors server-side and never
  returns a stack trace to the client.

## Limitations

This is a portfolio project, not a production SIEM:

- Detection is rule-based, not ML/AI-based, and will produce false
  positives -- see `docs/siem-concepts.md`.
- It does not replace a professional SIEM platform (Splunk, Elastic
  Security, Microsoft Sentinel, etc).
- The public demo uses synthetic data, clearly labeled as such.
- It does not perform automated incident response, and detection is not
  guaranteed to catch real attacks.
- The rate limiter is in-memory (per process) -- a real multi-instance
  deployment would need a shared store (e.g. Redis) instead.
- There is no authentication/authorization for the dashboard itself; every
  page is publicly readable, by design, for the demo.

## Future Improvements

- User authentication and role-based access for a non-demo deployment.
- Persisted, shared rate limiting for multi-instance deployments.
- Additional parsers (Windows Security event logs, cloud provider logs).
- An optional AI-assisted triage layer on top of (not replacing) rule-based
  detection -- see the master spec's "No Fake AI" principle.

## Disclaimer

SentinelLog is an educational/portfolio project. It is not intended for use
as a production security monitoring system and comes with no warranty or
guarantee of detection accuracy.
