from datetime import datetime, timedelta, timezone

from app.models.alert import Alert
from app.models.event import SecurityEvent
from app.models.incident import Incident
from correlation.engine import run_all_rules

BASE_TIME = datetime(2026, 1, 12, 10, 0, 0, tzinfo=timezone.utc)


def test_five_failures_plus_success_correlate_into_one_incident(db_session):
    """The flagship correlation case from docs/siem-concepts.md: five failed
    logins and one successful login are six separate rows in security_events,
    but should become exactly one Incident, not six unrelated alerts."""
    for i in range(5):
        db_session.add(
            SecurityEvent(
                timestamp=BASE_TIME + timedelta(seconds=i * 60),
                event_type="AUTHENTICATION_FAILURE",
                source="linux-auth",
                source_ip="198.51.100.7",
                username="admin",
                action="ssh_login",
                result="FAILURE",
                severity="LOW",
                message="failed login",
            )
        )
    db_session.add(
        SecurityEvent(
            timestamp=BASE_TIME + timedelta(seconds=5 * 60 + 30),
            event_type="AUTHENTICATION_SUCCESS",
            source="linux-auth",
            source_ip="198.51.100.7",
            username="admin",
            action="ssh_login",
            result="SUCCESS",
            severity="INFORMATIONAL",
            message="successful login",
        )
    )
    db_session.commit()

    alerts = run_all_rules(db_session)

    incidents = db_session.query(Incident).all()
    assert len(incidents) == 1
    incident = incidents[0]
    assert incident.severity == "HIGH"
    assert incident.username == "admin"
    assert len(incident.events) == 6

    compromise_alerts = [a for a in alerts if a.rule_id == "AUTH-COMP-002"]
    assert len(compromise_alerts) == 1
    assert compromise_alerts[0].incident_id == incident.id


def test_rerunning_detection_does_not_duplicate_alerts(db_session):
    """Detection re-scans the same events on every run; re-running it should
    not create a second alert/incident for the same underlying burst."""
    for i in range(5):
        db_session.add(
            SecurityEvent(
                timestamp=BASE_TIME + timedelta(seconds=i * 30),
                event_type="AUTHENTICATION_FAILURE",
                source="linux-auth",
                source_ip="192.0.2.99",
                username="root",
                action="ssh_login",
                result="FAILURE",
                severity="LOW",
                message="failed login",
            )
        )
    db_session.commit()

    first_run = run_all_rules(db_session)
    second_run = run_all_rules(db_session)

    assert len(first_run) == 1
    assert len(second_run) == 0
    assert db_session.query(Alert).count() == 1
    assert db_session.query(Incident).count() == 1


def test_single_event_finding_creates_alert_without_incident(db_session):
    db_session.add(
        SecurityEvent(
            timestamp=BASE_TIME,
            event_type="ADMIN_ACTION",
            source="application-server",
            username="alice",
            action="grant_admin_role",
            result="SUCCESS",
            severity="HIGH",
            message="alice granted admin role",
        )
    )
    db_session.commit()

    alerts = run_all_rules(db_session)

    assert len(alerts) == 1
    assert alerts[0].incident_id is None
    assert db_session.query(Incident).count() == 0
