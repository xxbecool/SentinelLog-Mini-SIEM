"""AUTH-BRUTE-001 -- Brute Force Detection.

5+ failed authentication attempts from the same source IP within a 5 minute
window is the signature of automated password guessing. HIGH severity because
a sustained, successful brute force attempt is a serious precursor to
compromise, even before any login succeeds.
"""

from collections import defaultdict
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.event import SecurityEvent
from detection_engine.base import DetectionRule, Finding
from detection_engine.risk_score import (
    FACTOR_FAILED_AUTH,
    FACTOR_SUSPICIOUS_IP_BEHAVIOR,
    compute_risk_score,
)

THRESHOLD_COUNT = 5
WINDOW = timedelta(minutes=5)


class BruteForceRule(DetectionRule):
    id = "AUTH-BRUTE-001"
    name = "Brute Force Detection"
    description = (
        "Flags a source IP that racks up repeated failed authentication attempts in a short "
        "window -- the signature of automated password guessing."
    )
    threshold = f"{THRESHOLD_COUNT}+ failed logins from the same source IP within {WINDOW.seconds // 60} minutes"
    severity = "HIGH"

    def evaluate(self, db: Session, *, since: datetime | None = None) -> list[Finding]:
        query = select(SecurityEvent).where(
            SecurityEvent.event_type == "AUTHENTICATION_FAILURE",
            SecurityEvent.source_ip.is_not(None),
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
            if i - start + 1 >= THRESHOLD_COUNT:
                burst = events[start : i + 1]
                usernames = sorted({e.username for e in burst if e.username})
                findings.append(self._build_finding(source_ip, burst, usernames))
                start = i + 1  # don't re-report the same burst as it keeps growing
        return findings

    def _build_finding(self, source_ip: str, burst: list[SecurityEvent], usernames: list[str]) -> Finding:
        event_ids = [event.id for event in burst]
        return Finding(
            rule_id=self.id,
            title="Potential Brute Force",
            severity=self.severity,
            description=(
                f"{len(burst)} failed authentication attempts from {source_ip} within "
                f"{WINDOW.seconds // 60} minutes."
            ),
            risk_score=compute_risk_score(
                {
                    "failed_auth": FACTOR_FAILED_AUTH * min(len(burst), 5),
                    "suspicious_ip_behavior": FACTOR_SUSPICIOUS_IP_BEHAVIOR,
                }
            ),
            event_ids=event_ids,
            source_ip=source_ip,
            username=usernames[0] if len(usernames) == 1 else None,
            evidence={
                "failed_attempts": len(burst),
                "window_minutes": WINDOW.seconds // 60,
                "usernames_targeted": usernames,
                "event_ids": event_ids,
            },
        )
