# Architecture

SentinelLog is built around one pipeline. Every stage below exists to serve
this flow -- nothing is built that doesn't.

```text
                 LOG SOURCES
                     |
          +----------+----------+
          |          |          |
       Linux       Web        Firewall
        Logs       Logs         Logs
          |          |          |
          +----------+----------+
                     |
              LOG INGESTION
                     |
                LOG PARSER
                     |
               NORMALIZATION
                     |
                PostgreSQL
                     |
             DETECTION ENGINE
                     |
              CORRELATION
                     |
                 ALERT
                     |
                INCIDENT
                     |
             ANALYST DASHBOARD
```

## What exists today

- **PostgreSQL schema** (`database/migrations/0001_init.sql`): all six core
  tables -- `security_events`, `detection_rules`, `alerts`, `incidents`,
  `incident_events`, `log_sources`.
- **Parsers** (`parsers/`): framework-free converters from raw log lines
  (Linux/SSH auth, Combined Log Format web access logs, a synthetic firewall
  format) into a normalized `ParsedEvent`.
- **FastAPI backend** (`backend/app`): log ingestion (`POST /api/logs`,
  API-key protected), the normalized `SecurityEvent` model, and a full read
  API for events, alerts, incidents, detection rules, IP/user analysis,
  dashboard summaries, log sources, and global search.
- **Detection engine** (`detection_engine/`): five independently-testable,
  rule-based detections -- see `docs/detection-rules.md` for the full catalog
  and the reasoning behind each threshold and severity.
- **Correlation engine** (`correlation/`): turns detection findings into
  `Alert` rows and, where the finding is backed by multiple events, `Incident`
  rows linked to their evidence.
- **Demo data** (`demo/`): a synthetic baseline dataset plus four named attack
  scenarios, runnable in bulk (`python -m demo.generator`) or one at a time
  via the scenario-launcher API used by the dashboard's "Demo Scenarios" panel.
- **Frontend** (`frontend/`): a Next.js + TypeScript + Tailwind dashboard --
  overview, event explorer, alerts, incidents (with a full investigation
  page), detection rules, IP/user analysis, log sources, architecture, and
  about pages.
- **Security hardening**: API-key auth on ingestion, in-memory rate limiting,
  security response headers, and a catch-all exception handler that never
  leaks stack traces.

## Stage-by-stage explanation

- **Log sources**: where security-relevant activity is produced. SentinelLog
  treats each as untrusted, arbitrarily-formatted input.
- **Log ingestion**: `POST /api/logs` accepts one structured JSON event at a
  time, validated with Pydantic and authenticated with an API key.
- **Log parser**: source-specific code (`parsers/linux_auth.py`,
  `web_server.py`, `firewall.py`) that turns one raw log line into structured
  fields -- e.g. extracting `username` and `source_ip` from an SSH "Failed
  password" line. Used by the demo generator to produce realistic `raw_log`
  values.
- **Normalization**: mapping parsed fields into the single `SecurityEvent`
  schema, so every source looks the same to everything downstream.
- **PostgreSQL**: the system of record for normalized events, alerts, rules,
  incidents, and log source inventory.
- **Detection engine**: rules that scan events for known-suspicious patterns
  and return `Finding`s -- never writing to the database directly.
- **Correlation**: `correlation/engine.py` decides whether a finding becomes
  a standalone alert or, when it's backed by 2+ related events, an incident
  with those events attached as evidence.
- **Alert**: the output of one detection rule firing, with severity,
  evidence, and a rule reference.
- **Incident**: the analyst-facing case that aggregates alerts and evidence
  and carries an investigation status (`OPEN`, `INVESTIGATING`, `CONTAINED`,
  `RESOLVED`, `FALSE_POSITIVE`).
- **Analyst dashboard**: the Next.js UI where all of the above is explored
  and investigated -- including an event's raw log side-by-side with its
  normalized form, and a one-click demo scenario launcher.

See `docs/siem-concepts.md` for definitions of the terms used here, and
`docs/detection-rules.md` for the full rule catalog and correlation logic.
