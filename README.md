# SentinelLog

Security Log Analyzer & Mini SIEM

> **Status: Phase 1 of 10.** This is a portfolio project built in phases; see
> [Roadmap](#roadmap) below for what exists today versus what's planned. There
> is no live demo or frontend yet -- see [Limitations](#limitations).

## Overview

SentinelLog is a lightweight, rule-based SIEM-style platform that demonstrates
the core SOC pipeline: raw security logs go in, normalized events come out,
detection rules flag suspicious patterns, correlation groups related events
into incidents, and an analyst investigates from there.

```text
RAW SECURITY LOG -> PARSER -> NORMALIZATION -> DATABASE
                 -> DETECTION ENGINE -> CORRELATION -> ALERT -> INCIDENT -> INVESTIGATION
```

It is explicitly **not** a production SIEM. See [Limitations](#limitations).

## Why I Built This

To demonstrate practical understanding of SOC workflows, log parsing and
normalization, rule-based detection engineering, and incident investigation --
not to build another generic analytics dashboard. The detection and
investigation workflow is the point; see `docs/siem-concepts.md` for the
concepts behind it.

## Architecture

See [`docs/architecture.md`](docs/architecture.md) for the full pipeline
diagram and a stage-by-stage explanation, and
[`docs/siem-concepts.md`](docs/siem-concepts.md) for definitions (what is a
security event, normalization, correlation, a SIEM, etc).

## What's built so far (Phase 1)

- **Database schema** (`database/migrations/0001_init.sql`): all six core
  tables -- `security_events`, `detection_rules`, `alerts`, `incidents`,
  `incident_events`, `log_sources` -- on PostgreSQL.
- **Normalized event model**: `SecurityEvent` (`backend/app/models/event.py`),
  the single schema every log source will eventually be parsed into.
- **FastAPI backend** (`backend/app`) exposing:
  - `GET /api/health`
  - `GET /api/events` (pagination, filtering by event type/severity/result/source
    IP/username, sorting by timestamp)
  - `GET /api/events/{id}`
  - Interactive API docs at `/docs` (Swagger) and `/redoc`.
- **Tests** (`backend/tests`) covering the API against SQLite, plus a manual
  end-to-end check against real PostgreSQL (including JSONB metadata
  round-tripping).
- **Docker Compose** for local Postgres + backend.

Nothing upstream of the database exists yet -- there's no ingestion endpoint,
parser, detection engine, correlation, or frontend. That's Phases 2-9; see
[Roadmap](#roadmap).

## Technology Stack

- **Backend**: Python, FastAPI, Pydantic, SQLAlchemy, Uvicorn
- **Database**: PostgreSQL (Supabase in the hosted environment, planned)
- **Frontend** (planned, Phase 5): Next.js, TypeScript, Tailwind CSS, Recharts
- **Hosting** (planned, Phase 9): Vercel (frontend), Railway/Render/Fly.io
  (backend), Supabase (database)

## Database Schema

See [`database/migrations/0001_init.sql`](database/migrations/0001_init.sql)
for the full DDL. Summary:

| Table | Purpose |
|---|---|
| `security_events` | Normalized events -- the output of parsing + normalization |
| `detection_rules` | Catalog of rule-based detections the engine can run |
| `alerts` | Output of the detection engine |
| `incidents` | Correlated groups of alerts/events an analyst investigates |
| `incident_events` | Many-to-many link between incidents and their evidence |
| `log_sources` | Inventory of where events come from |

## Installation

Requires Docker, or Python 3.11+ and a local PostgreSQL instance.

### Option A: Docker Compose (recommended)

```bash
cp .env.example .env
docker compose up --build
```

This starts PostgreSQL, applies the SQL migration, and starts the API at
`http://localhost:8000`. Interactive docs: `http://localhost:8000/docs`.

### Option B: Run locally

```bash
cp .env.example .env
# point DATABASE_URL in .env at a local Postgres instance, then:

cd backend
pip install -r requirements.txt
python -m app.db_init          # applies database/migrations/*.sql
uvicorn app.main:app --reload
```

### Running tests

```bash
cd backend
pip install -r requirements.txt
pytest
```

Tests run against an in-memory SQLite database for speed; the schema is kept
portable between SQLite and Postgres by design (see comments in
`backend/app/models/event.py` and `database/migrations/0001_init.sql`).

## API Documentation

Full interactive docs are served by FastAPI at `/docs` (Swagger UI) and
`/redoc` once the server is running. Current endpoints:

| Method | Path | Description |
|---|---|---|
| GET | `/api/health` | Liveness check |
| GET | `/api/events` | List normalized events (paginated, filterable, sortable) |
| GET | `/api/events/{id}` | Get one normalized event by ID |

Ingestion (`POST /api/logs`), alerts, incidents, detection rules, IP/user
analysis, and dashboard summary endpoints are planned for later phases (see
Roadmap).

## Security Considerations

- No secrets are committed; `.env.example` documents every variable a real
  deployment needs, with placeholder values only.
- Database access goes through SQLAlchemy's parameterized query builder --
  no raw string-interpolated SQL.
- CORS origins are explicitly configured via `CORS_ORIGINS`, not wildcarded.
- Planned for later phases: API-key authentication on log ingestion, rate
  limiting, and secure HTTP headers (see Roadmap, Phase 8).

## Limitations

This is a portfolio project, not a production SIEM:

- Detection (once built) is rule-based, not ML/AI-based, and will produce
  false positives -- see `docs/siem-concepts.md`.
- It does not replace a professional SIEM platform (Splunk, Elastic
  Security, Microsoft Sentinel, etc).
- The public demo (once built) uses synthetic data, clearly labeled as such.
- It does not perform automated incident response, and detection is not
  guaranteed to catch real attacks.
- There is currently no frontend and no hosted demo -- only the backend API
  described above exists today.

## Roadmap

- [x] **Phase 1** -- Project structure, PostgreSQL schema, FastAPI, normalized
      event model *(this phase)*
- [ ] **Phase 2** -- Log parsers, normalization, ingestion endpoint
- [ ] **Phase 3** -- Detection engine (brute force, multi-account, successful
      login after failures)
- [ ] **Phase 4** -- Correlation engine, incidents, evidence relationships
- [ ] **Phase 5** -- Next.js dashboard, event explorer, alerts, incidents
- [ ] **Phase 6** -- IP/user investigation, detection rules page
- [ ] **Phase 7** -- Demo scenarios, scenario launcher, synthetic dataset
- [ ] **Phase 8** -- Security hardening (auth, rate limiting, CORS, headers)
- [ ] **Phase 9** -- Deployment (Vercel, Railway/Render/Fly.io, Supabase)
- [ ] **Phase 10** -- Screenshots, demo video, final documentation pass

## Disclaimer

SentinelLog is an educational/portfolio project. It is not intended for use
as a production security monitoring system and comes with no warranty or
guarantee of detection accuracy.
