from datetime import datetime, timedelta, timezone

from app.models.event import SecurityEvent
from detection_engine.account_anomaly import MultiAccountRule
from detection_engine.brute_force import BruteForceRule
from detection_engine.privilege_escalation import PrivilegeEscalationRule
from detection_engine.suspicious_login import AccountCompromiseRule
from detection_engine.web_attack import WebScanningRule

BASE_TIME = datetime(2026, 1, 12, 10, 0, 0, tzinfo=timezone.utc)


def _auth_event(offset_seconds: int, *, event_type: str, source_ip: str = "198.51.100.10", username: str = "admin"):
    return SecurityEvent(
        timestamp=BASE_TIME + timedelta(seconds=offset_seconds),
        event_type=event_type,
        source="linux-auth",
        source_ip=source_ip,
        username=username,
        action="ssh_login",
        result="FAILURE" if event_type == "AUTHENTICATION_FAILURE" else "SUCCESS",
        severity="LOW" if event_type == "AUTHENTICATION_FAILURE" else "INFORMATIONAL",
        message="test",
    )


class TestBruteForceRule:
    rule = BruteForceRule()

    def test_fires_on_five_failures_in_five_minutes(self, db_session):
        for i in range(5):
            db_session.add(_auth_event(i * 30, event_type="AUTHENTICATION_FAILURE"))
        db_session.commit()

        findings = self.rule.evaluate(db_session)
        assert len(findings) == 1
        assert findings[0].rule_id == "AUTH-BRUTE-001"
        assert findings[0].source_ip == "198.51.100.10"
        assert len(findings[0].event_ids) == 5

    def test_does_not_fire_on_four_failures(self, db_session):
        for i in range(4):
            db_session.add(_auth_event(i * 30, event_type="AUTHENTICATION_FAILURE"))
        db_session.commit()

        assert self.rule.evaluate(db_session) == []

    def test_does_not_fire_when_spread_outside_window(self, db_session):
        for i in range(5):
            db_session.add(_auth_event(i * 400, event_type="AUTHENTICATION_FAILURE"))  # 400s apart > 5 min window
        db_session.commit()

        assert self.rule.evaluate(db_session) == []

    def test_normal_successful_logins_do_not_fire(self, db_session):
        for i in range(5):
            db_session.add(_auth_event(i * 30, event_type="AUTHENTICATION_SUCCESS"))
        db_session.commit()

        assert self.rule.evaluate(db_session) == []


class TestAccountCompromiseRule:
    rule = AccountCompromiseRule()

    def test_fires_on_failures_then_success(self, db_session):
        for i in range(5):
            db_session.add(_auth_event(i * 60, event_type="AUTHENTICATION_FAILURE"))
        db_session.add(_auth_event(5 * 60 + 30, event_type="AUTHENTICATION_SUCCESS"))
        db_session.commit()

        findings = self.rule.evaluate(db_session)
        assert len(findings) == 1
        assert findings[0].rule_id == "AUTH-COMP-002"
        assert findings[0].username == "admin"
        assert len(findings[0].event_ids) == 6

    def test_does_not_fire_on_failures_without_success(self, db_session):
        for i in range(5):
            db_session.add(_auth_event(i * 60, event_type="AUTHENTICATION_FAILURE"))
        db_session.commit()

        assert self.rule.evaluate(db_session) == []

    def test_does_not_fire_on_success_alone(self, db_session):
        db_session.add(_auth_event(0, event_type="AUTHENTICATION_SUCCESS"))
        db_session.commit()

        assert self.rule.evaluate(db_session) == []


class TestMultiAccountRule:
    rule = MultiAccountRule()

    def test_fires_on_five_distinct_usernames(self, db_session):
        usernames = ["alice", "bob", "carol", "dave", "erin"]
        for i, username in enumerate(usernames):
            db_session.add(
                _auth_event(i * 30, event_type="AUTHENTICATION_FAILURE", username=username)
            )
        db_session.commit()

        findings = self.rule.evaluate(db_session)
        assert len(findings) == 1
        assert findings[0].rule_id == "AUTH-MULTI-003"
        assert findings[0].evidence["distinct_usernames"] == 5

    def test_does_not_fire_on_one_username_repeated(self, db_session):
        for i in range(10):
            db_session.add(_auth_event(i * 30, event_type="AUTHENTICATION_FAILURE", username="admin"))
        db_session.commit()

        assert self.rule.evaluate(db_session) == []


class TestWebScanningRule:
    rule = WebScanningRule()

    def test_fires_on_repeated_403_404_across_paths(self, db_session):
        for i in range(10):
            db_session.add(
                SecurityEvent(
                    timestamp=BASE_TIME + timedelta(seconds=i * 10),
                    event_type="WEB_REQUEST",
                    source="web-server",
                    source_ip="192.0.2.50",
                    action="GET",
                    result="FAILURE",
                    severity="LOW",
                    message="scan",
                    event_metadata={"path": f"/secret-{i % 6}", "status": 404 if i % 2 else 403},
                )
            )
        db_session.commit()

        findings = self.rule.evaluate(db_session)
        assert len(findings) == 1
        assert findings[0].rule_id == "WEB-SCAN-004"

    def test_does_not_fire_on_normal_200_traffic(self, db_session):
        for i in range(10):
            db_session.add(
                SecurityEvent(
                    timestamp=BASE_TIME + timedelta(seconds=i * 10),
                    event_type="WEB_REQUEST",
                    source="web-server",
                    source_ip="203.0.113.20",
                    action="GET",
                    result="SUCCESS",
                    severity="INFORMATIONAL",
                    message="normal",
                    event_metadata={"path": "/", "status": 200},
                )
            )
        db_session.commit()

        assert self.rule.evaluate(db_session) == []


class TestPrivilegeEscalationRule:
    rule = PrivilegeEscalationRule()

    def test_fires_on_first_admin_action(self, db_session):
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

        findings = self.rule.evaluate(db_session)
        assert len(findings) == 1
        assert findings[0].rule_id == "PRIV-ESC-005"
        assert findings[0].username == "alice"

    def test_does_not_fire_on_second_admin_action(self, db_session):
        db_session.add(
            SecurityEvent(
                timestamp=BASE_TIME,
                event_type="ADMIN_ACTION",
                source="application-server",
                username="admin",
                action="routine_admin_task",
                result="SUCCESS",
                severity="HIGH",
                message="first",
            )
        )
        db_session.add(
            SecurityEvent(
                timestamp=BASE_TIME + timedelta(hours=1),
                event_type="ADMIN_ACTION",
                source="application-server",
                username="admin",
                action="routine_admin_task",
                result="SUCCESS",
                severity="HIGH",
                message="second",
            )
        )
        db_session.commit()

        findings = self.rule.evaluate(db_session)
        assert len(findings) == 1  # only the first occurrence is flagged
