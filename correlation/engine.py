"""Turns detection findings into Alerts and, when a finding is backed by
correlated events, Incidents.

This is what makes SentinelLog a SIEM rather than a log viewer with rules
bolted on top: five failed logins and one successful login are six
unremarkable rows in security_events on their own, but the account-compromise
rule's finding groups them into one Incident with its own timeline (see
docs/siem-concepts.md for what "correlation" means here).
"""

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.alert import Alert
from app.models.event import SecurityEvent
from app.models.incident import Incident, incident_events
from correlation.rules import should_create_incident
from detection_engine.base import Finding
from detection_engine.registry import ALL_RULES


def run_all_rules(db: Session, *, since: datetime | None = None) -> list[Alert]:
    """Run every detection rule and correlate the results into alerts/incidents.

    `since` scopes the scan to recent events (used after a single ingestion,
    for a fast incremental check); pass None for a full historical scan
    (used once after seeding the demo dataset). Commits before returning so
    callers get real IDs back.
    """
    created: list[Alert] = []
    for rule in ALL_RULES:
        for finding in rule.evaluate(db, since=since):
            alert = _correlate(db, finding)
            if alert is not None:
                created.append(alert)
    db.commit()
    for alert in created:
        db.refresh(alert)
    return created


def _correlate(db: Session, finding: Finding) -> Alert | None:
    if _is_duplicate(db, finding):
        return None

    incident_id = None
    if should_create_incident(len(finding.event_ids)):
        incident_id = _create_incident(db, finding)

    alert = Alert(
        rule_id=finding.rule_id,
        severity=finding.severity,
        title=finding.title,
        description=finding.description,
        source_ip=finding.source_ip,
        username=finding.username,
        risk_score=finding.risk_score,
        status="OPEN",
        evidence=finding.evidence,
        incident_id=incident_id,
    )
    db.add(alert)
    db.flush()
    return alert


# AUTH-BRUTE-001's condition ("5+ failures, one IP, 5 min") is a strict
# generalization of both of these: a failed-then-succeeded sequence and a
# many-usernames-from-one-IP sequence both trivially also look like a plain
# brute force. When one of the richer rules already explains a burst, a
# plain brute-force finding over the same events is noise, not a second
# story -- so it defers to them instead of creating a redundant incident.
_BRUTE_FORCE_DEFERS_TO = ("AUTH-COMP-002", "AUTH-MULTI-003")


def _is_duplicate(db: Session, finding: Finding) -> bool:
    """A finding duplicates an already-recorded alert if it shares at least
    one underlying event with an existing alert for the same rule (and, for
    AUTH-BRUTE-001 specifically, the richer rules it defers to -- see
    _BRUTE_FORCE_DEFERS_TO) on the same source IP.

    Detection re-scans the same events on every run (there's no separate
    "already processed" ledger), so the same-rule half of this check is what
    stops every ingestion from re-alerting on an unchanged burst forever."""
    rule_ids = [finding.rule_id]
    if finding.rule_id == "AUTH-BRUTE-001":
        rule_ids.extend(_BRUTE_FORCE_DEFERS_TO)

    existing = db.scalars(
        select(Alert).where(Alert.source_ip == finding.source_ip, Alert.rule_id.in_(rule_ids))
    ).all()
    new_ids = set(finding.event_ids)
    return any(set((alert.evidence or {}).get("event_ids", [])) & new_ids for alert in existing)


def _create_incident(db: Session, finding: Finding) -> str:
    incident_id = _next_incident_id(db)
    incident = Incident(
        id=incident_id,
        title=finding.title,
        description=finding.description,
        severity=finding.severity,
        status="OPEN",
        source_ip=finding.source_ip,
        username=finding.username,
        risk_score=finding.risk_score,
    )
    db.add(incident)
    db.flush()

    events = db.scalars(select(SecurityEvent).where(SecurityEvent.id.in_(finding.event_ids))).all()
    for event in events:
        db.execute(incident_events.insert().values(incident_id=incident_id, event_id=event.id))

    return incident_id


def _next_incident_id(db: Session) -> str:
    count = db.scalar(select(func.count()).select_from(Incident)) or 0
    return f"INC-{count + 1:05d}"
