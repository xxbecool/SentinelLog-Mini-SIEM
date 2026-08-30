"""WEB-SCAN-004 -- Web Scanning Detection.

A source IP generating many 403/404 responses across many distinct paths in
a short window looks like automated endpoint/directory scanning rather than
a real user hitting a handful of broken links. This rule only detects and
logs the pattern -- it does not attempt to identify or replicate any
exploitation technique.
"""

from collections import defaultdict
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.event import SecurityEvent
from detection_engine.base import DetectionRule, Finding
from detection_engine.risk_score import FACTOR_SUSPICIOUS_IP_BEHAVIOR, compute_risk_score

THRESHOLD_REQUESTS = 10
THRESHOLD_PATHS = 5
WINDOW = timedelta(minutes=10)
SCAN_STATUS_CODES = {403, 404}


class WebScanningRule(DetectionRule):
    id = "WEB-SCAN-004"
    name = "Web Scanning Detection"
    description = (
        "Flags a source IP generating many 403/404 responses across many distinct paths in a "
        "short window -- consistent with automated endpoint/directory scanning."
    )
    threshold = (
        f"{THRESHOLD_REQUESTS}+ 403/404 responses across {THRESHOLD_PATHS}+ distinct paths from one "
        f"source IP within {WINDOW.seconds // 60} minutes"
    )
    severity = "MEDIUM"

    def evaluate(self, db: Session, *, since: datetime | None = None) -> list[Finding]:
        query = select(SecurityEvent).where(
            SecurityEvent.event_type == "WEB_REQUEST",
            SecurityEvent.source_ip.is_not(None),
        )
        if since is not None:
            query = query.where(SecurityEvent.timestamp >= since)
        query = query.order_by(SecurityEvent.source_ip, SecurityEvent.timestamp)

        by_ip: dict[str, list[SecurityEvent]] = defaultdict(list)
        for event in db.scalars(query):
            status = (event.event_metadata or {}).get("status")
            if status in SCAN_STATUS_CODES:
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
            paths = {(e.event_metadata or {}).get("path") for e in window_events}
            paths.discard(None)
            if len(window_events) >= THRESHOLD_REQUESTS and len(paths) >= THRESHOLD_PATHS:
                findings.append(self._build_finding(source_ip, window_events, paths))
                start = i + 1
        return findings

    def _build_finding(self, source_ip: str, window_events: list[SecurityEvent], paths: set[str]) -> Finding:
        event_ids = [event.id for event in window_events]
        status_counts: dict[int, int] = defaultdict(int)
        for event in window_events:
            status_counts[(event.event_metadata or {}).get("status")] += 1

        return Finding(
            rule_id=self.id,
            title="Potential Web Scanning",
            severity=self.severity,
            description=(
                f"{source_ip} generated {len(window_events)} 403/404 responses across {len(paths)} distinct "
                f"paths within {WINDOW.seconds // 60} minutes."
            ),
            risk_score=compute_risk_score({"suspicious_ip_behavior": FACTOR_SUSPICIOUS_IP_BEHAVIOR}),
            event_ids=event_ids,
            source_ip=source_ip,
            username=None,
            evidence={
                "request_count": len(window_events),
                "distinct_paths": sorted(paths),
                "status_counts": dict(status_counts),
                "window_minutes": WINDOW.seconds // 60,
                "event_ids": event_ids,
            },
        )
