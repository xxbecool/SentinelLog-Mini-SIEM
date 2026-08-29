-- SentinelLog initial schema (Phase 1)
--
-- Creates the six core tables the whole pipeline is built around:
--   security_events   -- normalized events, the output of parsing + normalization
--   detection_rules   -- catalog of rule-based detections the engine can run
--   alerts            -- output of the detection engine
--   incidents         -- correlated groups of alerts/events an analyst investigates
--   incident_events   -- many-to-many link between incidents and their evidence
--   log_sources       -- inventory of where events come from
--
-- Design notes:
--   * IDs are stored as VARCHAR rather than native UUID. The application (not the
--     database) generates IDs, so this keeps the Python <-> SQL type mapping simple
--     and lets the same schema run unmodified against SQLite in tests.
--   * IP addresses are stored as VARCHAR(45) (long enough for IPv6) rather than INET,
--     again to avoid driver-specific type adaptation and keep the schema portable.
--   * severity/result/status are constrained with CHECK instead of native ENUM types
--     so a new value only requires a migration, not an ALTER TYPE.

CREATE TABLE IF NOT EXISTS security_events (
    id                 VARCHAR(36) PRIMARY KEY,
    timestamp          TIMESTAMPTZ NOT NULL,
    event_type         VARCHAR(64) NOT NULL,
    source             VARCHAR(64) NOT NULL,
    source_ip          VARCHAR(45),
    destination_ip     VARCHAR(45),
    source_port        INTEGER,
    destination_port   INTEGER,
    username           VARCHAR(128),
    action             VARCHAR(64),
    result             VARCHAR(32) NOT NULL CHECK (result IN ('SUCCESS', 'FAILURE', 'UNKNOWN')),
    severity           VARCHAR(16) NOT NULL CHECK (severity IN ('INFORMATIONAL', 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
    message            TEXT,
    raw_log            TEXT,
    metadata           JSONB,
    created_at         TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_security_events_timestamp  ON security_events (timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_security_events_source_ip  ON security_events (source_ip);
CREATE INDEX IF NOT EXISTS idx_security_events_username   ON security_events (username);
CREATE INDEX IF NOT EXISTS idx_security_events_severity   ON security_events (severity);
CREATE INDEX IF NOT EXISTS idx_security_events_event_type ON security_events (event_type);

CREATE TABLE IF NOT EXISTS detection_rules (
    id            VARCHAR(64) PRIMARY KEY,
    name          VARCHAR(128) NOT NULL,
    description   TEXT,
    threshold     TEXT,
    severity      VARCHAR(16) NOT NULL CHECK (severity IN ('INFORMATIONAL', 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
    enabled       BOOLEAN NOT NULL DEFAULT TRUE,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS incidents (
    id            VARCHAR(32) PRIMARY KEY,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
    title         VARCHAR(255) NOT NULL,
    description   TEXT,
    severity      VARCHAR(16) NOT NULL CHECK (severity IN ('INFORMATIONAL', 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
    status        VARCHAR(32) NOT NULL DEFAULT 'OPEN'
                  CHECK (status IN ('OPEN', 'INVESTIGATING', 'CONTAINED', 'RESOLVED', 'FALSE_POSITIVE')),
    source_ip     VARCHAR(45),
    username      VARCHAR(128),
    risk_score    INTEGER NOT NULL DEFAULT 0 CHECK (risk_score BETWEEN 0 AND 100),
    notes         TEXT
);

CREATE INDEX IF NOT EXISTS idx_incidents_status   ON incidents (status);
CREATE INDEX IF NOT EXISTS idx_incidents_severity ON incidents (severity);

CREATE TABLE IF NOT EXISTS alerts (
    id            VARCHAR(36) PRIMARY KEY,
    timestamp     TIMESTAMPTZ NOT NULL DEFAULT now(),
    rule_id       VARCHAR(64) REFERENCES detection_rules (id),
    severity      VARCHAR(16) NOT NULL CHECK (severity IN ('INFORMATIONAL', 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
    title         VARCHAR(255) NOT NULL,
    description   TEXT,
    source_ip     VARCHAR(45),
    username      VARCHAR(128),
    risk_score    INTEGER NOT NULL DEFAULT 0 CHECK (risk_score BETWEEN 0 AND 100),
    status        VARCHAR(32) NOT NULL DEFAULT 'OPEN',
    evidence      JSONB,
    -- Not in the original design doc's schema; an additive, nullable link so
    -- the UI can list "alerts belonging to this incident" without a join table.
    incident_id   VARCHAR(32) REFERENCES incidents (id),
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_alerts_timestamp   ON alerts (timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_alerts_source_ip   ON alerts (source_ip);
CREATE INDEX IF NOT EXISTS idx_alerts_severity    ON alerts (severity);
CREATE INDEX IF NOT EXISTS idx_alerts_incident_id ON alerts (incident_id);

CREATE TABLE IF NOT EXISTS incident_events (
    incident_id   VARCHAR(32) NOT NULL REFERENCES incidents (id) ON DELETE CASCADE,
    event_id      VARCHAR(36) NOT NULL REFERENCES security_events (id) ON DELETE CASCADE,
    PRIMARY KEY (incident_id, event_id)
);

CREATE TABLE IF NOT EXISTS log_sources (
    id                VARCHAR(64) PRIMARY KEY,
    name              VARCHAR(128) NOT NULL,
    type              VARCHAR(64) NOT NULL,
    status            VARCHAR(16) NOT NULL DEFAULT 'OFFLINE' CHECK (status IN ('ONLINE', 'OFFLINE', 'DEGRADED')),
    events_received   INTEGER NOT NULL DEFAULT 0,
    last_event        TIMESTAMPTZ
);
