# Architecture

SentinelLog is built around one pipeline. Every phase of the project adds one
more stage to it -- nothing is built that doesn't serve this flow.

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
              LOG INGESTION            (Phase 2)
                     |
                LOG PARSER             (Phase 2)
                     |
               NORMALIZATION           (Phase 2)
                     |
                PostgreSQL             (Phase 1 -- done)
                     |
             DETECTION ENGINE          (Phase 3)
                     |
              CORRELATION              (Phase 4)
                     |
                 ALERT                 (Phase 3/4)
                     |
                INCIDENT                (Phase 4)
                     |
             ANALYST DASHBOARD          (Phase 5/6)
```

## Current status: Phase 1

What exists today:

- **PostgreSQL schema** (`database/migrations/0001_init.sql`) for all six core
  tables: `security_events`, `detection_rules`, `alerts`, `incidents`,
  `incident_events`, `log_sources`.
- **FastAPI backend** (`backend/app`) with the normalized `SecurityEvent`
  model, a read API (`GET /api/events`, `GET /api/events/{id}`), pagination,
  filtering, and `GET /api/health`.
- **Tests** covering the API against both SQLite (fast, in unit tests) and
  real Postgres (manually verified end-to-end, including JSONB metadata
  round-tripping).

Nothing upstream of the database exists yet: there is no ingestion endpoint,
no parser, no detection engine, no correlation, and no frontend. Rows have to
be inserted directly today. That is intentional -- Phase 1's job is to prove
the foundation (schema + API + normalized model) is solid before building on
top of it.

## Stage-by-stage explanation

- **Log sources**: where security-relevant activity is produced (an SSH
  server, a web server, a firewall). SentinelLog treats each as untrusted,
  arbitrarily-formatted input.
- **Log ingestion**: the entry point that accepts raw logs, either pushed as
  structured JSON (`POST /api/logs`) or read from a source-specific parser.
- **Log parser**: source-specific code that turns one raw log line into
  structured fields (e.g. extracting `username` and `source_ip` from an SSH
  "Failed password" line).
- **Normalization**: mapping parsed fields into the single `SecurityEvent`
  schema, so every source looks the same to everything downstream.
- **PostgreSQL**: the system of record for normalized events, alerts, rules,
  incidents, and log source inventory.
- **Detection engine**: a set of independently-testable rules that scan
  events for known-suspicious patterns (brute force, account compromise,
  multi-account attacks, web scanning, privilege escalation).
- **Correlation**: groups related events/alerts that tell one story (e.g. a
  brute-force burst immediately followed by a successful login) into a
  single incident, rather than leaving an analyst to connect the dots.
- **Alert**: the output of one detection rule firing, with severity,
  evidence, and a rule reference.
- **Incident**: the analyst-facing case that aggregates alerts and evidence
  and carries an investigation status.
- **Analyst dashboard**: the Next.js UI where all of the above is explored
  and investigated.

See `docs/siem-concepts.md` for definitions of the terms used here, and
`docs/detection-rules.md` for the rule catalog (populated in Phase 3).
