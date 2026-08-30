"""AUTH-MULTI-003 -- Multiple Account Authentication Attempts.

One source IP authenticating (successfully or not) against many distinct
usernames in a short window is consistent with credential stuffing or
username enumeration, not a single user mistyping their own username.
Severity escalates from MEDIUM to HIGH as the number of targeted accounts
grows.
"""

from collections import defaultdict
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.event import SecurityEvent
from detection_engine.base import DetectionRule, Finding
from detection_engine.risk_score import (
    FACTOR_MULTIPLE_ACCOUNTS_TARGETED,
    FACTOR_SUSPICIOUS_IP_BEHAVIOR,
    compute_risk_score,
)

THRESHOLD_USERNAMES = 5
HIGH_SEVERITY_USERNAMES = 10
WINDOW = timedelta(minutes=10)


class MultiAccountRule(DetectionRule):
    id = "AUTH-MULTI-003"
    name = "Multiple Account Authentication Attempts"
    description = (
        "Flags a single source IP attempting to authenticate as many different usernames in a "
        "short window -- consistent with credential stuffing or username enumeration."
    )
    threshold = (
        f"{THRESHOLD_USERNAMES}+ distinct usernames from one source IP within {WINDOW.seconds // 60} minutes"
    )
    severity = "MEDIUM"  # escalates to HIGH at HIGH_SEVERITY_USERNAMES+ distinct usernames

    def evaluate(self, db: Session, *, since: datetime | None = None) -> list[Finding]:
        query = select(SecurityEvent).where(
            SecurityEvent.event_type.in_(["AUTHENTICATION_FAILURE", "AUTHENTICATION_SUCCESS"]),
            SecurityEvent.source_ip.is_not(None),
            SecurityEvent.username.is_not(None),
        )
        if since is not None:
            query = query.where(SecurityEvent.timestamp >= since)
        query = query.order_by(SecurityEvent.source_ip, SecurityEvent.timestamp)

        by_ip: dict[str, list[SecurityEvent]] = defaultdict(list)
        for event in db.scalars(query):
            by_ip[event.source_ip].append(event)

        findings: list[Finding] = []
        for source_ip, events in by_ip.items():
            findings.extend(self._find_bursts(source_ip, events))
        return findings

    def _find_bursts(self, source_ip: str, events: list[SecurityEvent]) -> list[Finding]:
        findings: list[Finding] = []
        start = 0
        for i in range(len(events)):
            while events[i].timestamp - events[start].timestamp > WINDOW:
                start += 1
            window_events = events[start : i + 1]
            usernames = {e.username for e in window_events}
            if len(usernames) >= THRESHOLD_USERNAMES:
                findings.append(self._build_finding(source_ip, window_events, sorted(usernames)))
                start = i + 1
        return findings

    def _build_finding(self, source_ip: str, window_events: list[SecurityEvent], usernames: list[str]) -> Finding:
        event_ids = [event.id for event in window_events]
        severity = "HIGH" if len(usernames) >= HIGH_SEVERITY_USERNAMES else "MEDIUM"
        return Finding(
            rule_id=self.id,
            title="Multiple Account Authentication Attempts",
            severity=severity,
            description=(
                f"{source_ip} attempted to authenticate as {len(usernames)} different usernames within "
                f"{WINDOW.seconds // 60} minutes."
            ),
            risk_score=compute_risk_score(
                {
                    "multiple_accounts_targeted": FACTOR_MULTIPLE_ACCOUNTS_TARGETED,
                    "suspicious_ip_behavior": FACTOR_SUSPICIOUS_IP_BEHAVIOR,
                }
            ),
            event_ids=event_ids,
            source_ip=source_ip,
            username=None,
            evidence={
                "distinct_usernames": len(usernames),
                "usernames": usernames,
                "window_minutes": WINDOW.seconds // 60,
                "event_ids": event_ids,
            },
        )
