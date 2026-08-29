"""AUTH-COMP-002 -- Successful Login After Failed Attempts.

5+ failed authentication attempts against one account followed, within 10
minutes, by a successful login for that same account. This is exactly the
sequence section 19/20 of the design spec walks through: six otherwise
unremarkable events (five failures, one success) become one incident.

Named "Possible Account Compromise" and phrased as a potentially suspicious
sequence, not a confirmed compromise -- a legitimate user who mistypes their
password five times before getting it right produces the same pattern.
"""

from collections import defaultdict
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.event import SecurityEvent
from detection_engine.base import DetectionRule, Finding
from detection_engine.risk_score import FACTOR_SUCCESS_AFTER_BRUTE_FORCE, compute_risk_score

THRESHOLD_FAILURES = 5
WINDOW = timedelta(minutes=10)


class AccountCompromiseRule(DetectionRule):
    id = "AUTH-COMP-002"
    name = "Successful Login After Failed Attempts"
    description = (
        "Flags an account that logs in successfully shortly after a burst of failed attempts "
        "against it -- a pattern consistent with (but not proof of) a brute force attack that "
        "eventually succeeded."
    )
    threshold = (
        f"{THRESHOLD_FAILURES}+ failures followed by a success, same account, "
        f"within {WINDOW.seconds // 60} minutes"
    )
    severity = "HIGH"

    def evaluate(self, db: Session, *, since: datetime | None = None) -> list[Finding]:
        query = select(SecurityEvent).where(
            SecurityEvent.event_type.in_(["AUTHENTICATION_FAILURE", "AUTHENTICATION_SUCCESS"]),
            SecurityEvent.username.is_not(None),
        )
        if since is not None:
            query = query.where(SecurityEvent.timestamp >= since)
        query = query.order_by(SecurityEvent.username, SecurityEvent.timestamp)

        by_user: dict[str, list[SecurityEvent]] = defaultdict(list)
        for event in db.scalars(query):
            by_user[event.username].append(event)

        findings: list[Finding] = []
        for username, events in by_user.items():
            findings.extend(self._scan_user(username, events))
        return findings

    def _scan_user(self, username: str, events: list[SecurityEvent]) -> list[Finding]:
        findings: list[Finding] = []
        pending_failures: list[SecurityEvent] = []

        for event in events:
            if event.event_type == "AUTHENTICATION_FAILURE":
                pending_failures.append(event)
                pending_failures = [f for f in pending_failures if event.timestamp - f.timestamp <= WINDOW]
            elif event.event_type == "AUTHENTICATION_SUCCESS":
                recent_failures = [f for f in pending_failures if event.timestamp - f.timestamp <= WINDOW]
                if len(recent_failures) >= THRESHOLD_FAILURES:
                    findings.append(self._build_finding(username, recent_failures, event))
                pending_failures = []

        return findings

    def _build_finding(self, username: str, failures: list[SecurityEvent], success: SecurityEvent) -> Finding:
        event_ids = [f.id for f in failures] + [success.id]
        source_ips = sorted({f.source_ip for f in failures if f.source_ip})
        return Finding(
            rule_id=self.id,
            title="Possible Account Compromise",
            severity=self.severity,
            description=(
                f"{len(failures)} failed authentication attempts against '{username}' were followed by a "
                f"successful login within {WINDOW.seconds // 60} minutes -- a potentially suspicious "
                "authentication sequence, not confirmed compromise."
            ),
            risk_score=compute_risk_score({"success_after_brute_force": FACTOR_SUCCESS_AFTER_BRUTE_FORCE}),
            event_ids=event_ids,
            source_ip=success.source_ip or (source_ips[0] if source_ips else None),
            username=username,
            evidence={
                "failed_attempts": len(failures),
                "window_minutes": WINDOW.seconds // 60,
                "source_ips": source_ips,
                "success_event_id": success.id,
                "event_ids": event_ids,
            },
        )
