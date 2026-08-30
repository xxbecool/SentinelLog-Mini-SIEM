"""PRIV-ESC-005 -- Potential Privilege Escalation.

Flags a username performing an administrative action (event_type
ADMIN_ACTION) with no prior history of privileged activity -- a normal user
account suddenly exercising admin access. This relies on the event's
relationship to that user's history, not on any single event in isolation.
"""

from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.event import SecurityEvent
from detection_engine.base import DetectionRule, Finding
from detection_engine.risk_score import FACTOR_UNEXPECTED_PRIVILEGED_ACTION, compute_risk_score


class PrivilegeEscalationRule(DetectionRule):
    id = "PRIV-ESC-005"
    name = "Potential Privilege Escalation"
    description = (
        "Flags a username performing an administrative action for the first time in its observed "
        "history -- a previously normal account suddenly exercising privileged access."
    )
    threshold = "First observed ADMIN_ACTION event for a username with no earlier admin activity"
    severity = "HIGH"

    def evaluate(self, db: Session, *, since: datetime | None = None) -> list[Finding]:
        query = select(SecurityEvent).where(
            SecurityEvent.event_type == "ADMIN_ACTION",
            SecurityEvent.username.is_not(None),
        )
        if since is not None:
            query = query.where(SecurityEvent.timestamp >= since)
        query = query.order_by(SecurityEvent.username, SecurityEvent.timestamp)

        findings: list[Finding] = []
        already_flagged: set[str] = set()

        for event in db.scalars(query):
            if event.username in already_flagged:
                continue

            prior_admin_actions = db.scalar(
                select(func.count())
                .select_from(SecurityEvent)
                .where(
                    SecurityEvent.username == event.username,
                    SecurityEvent.event_type == "ADMIN_ACTION",
                    SecurityEvent.timestamp < event.timestamp,
                )
            )
            if prior_admin_actions == 0:
                findings.append(self._build_finding(event))
                already_flagged.add(event.username)

        return findings

    def _build_finding(self, event: SecurityEvent) -> Finding:
        return Finding(
            rule_id=self.id,
            title="Potential Privilege Escalation",
            severity=self.severity,
            description=(
                f"'{event.username}' performed an administrative action "
                f"({event.action or 'admin action'}) with no prior history of privileged activity."
            ),
            risk_score=compute_risk_score(
                {"unexpected_privileged_action": FACTOR_UNEXPECTED_PRIVILEGED_ACTION}
            ),
            event_ids=[event.id],
            source_ip=event.source_ip,
            username=event.username,
            evidence={
                "action": event.action,
                "event_id": event.id,
                "timestamp": event.timestamp.isoformat(),
            },
        )
