from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.alert import Alert
from app.models.event import SecurityEvent
from app.models.incident import Incident
from app.schemas.dashboard import DashboardSummary, TimelinePoint, TopSourceIP

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

_SEVERITIES = ["INFORMATIONAL", "LOW", "MEDIUM", "HIGH", "CRITICAL"]

# range -> (lookback window, bucket size)
_RANGE_CONFIG: dict[str, tuple[timedelta, timedelta]] = {
    "1h": (timedelta(hours=1), timedelta(minutes=5)),
    "6h": (timedelta(hours=6), timedelta(minutes=30)),
    "24h": (timedelta(hours=24), timedelta(hours=1)),
    "7d": (timedelta(days=7), timedelta(hours=6)),
}


@router.get("/summary", response_model=DashboardSummary)
def get_summary(db: Annotated[Session, Depends(get_db)]) -> DashboardSummary:
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

    events_today = db.scalar(
        select(func.count()).select_from(SecurityEvent).where(SecurityEvent.timestamp >= today_start)
    ) or 0
    total_alerts = db.scalar(select(func.count()).select_from(Alert)) or 0
    open_incidents = db.scalar(
        select(func.count()).select_from(Incident).where(Incident.status.in_(["OPEN", "INVESTIGATING"]))
    ) or 0
    high_severity_alerts = db.scalar(
        select(func.count()).select_from(Alert).where(Alert.severity == "HIGH")
    ) or 0
    critical_severity_alerts = db.scalar(
        select(func.count()).select_from(Alert).where(Alert.severity == "CRITICAL")
    ) or 0

    severity_distribution = {severity: 0 for severity in _SEVERITIES}
    for severity, count in db.execute(
        select(SecurityEvent.severity, func.count()).group_by(SecurityEvent.severity)
    ):
        severity_distribution[severity] = count

    return DashboardSummary(
        events_today=events_today,
        alerts=total_alerts,
        open_incidents=open_incidents,
        high_severity_alerts=high_severity_alerts,
        critical_severity_alerts=critical_severity_alerts,
        severity_distribution=severity_distribution,
    )


@router.get("/timeline", response_model=list[TimelinePoint])
def get_timeline(
    db: Annotated[Session, Depends(get_db)], range: str = Query("24h", pattern="^(1h|6h|24h|7d)$")
) -> list[TimelinePoint]:
    window, bucket = _RANGE_CONFIG[range]
    now = datetime.now(timezone.utc)
    since = now - window
    bucket_seconds = int(bucket.total_seconds())

    counts: dict[float, int] = defaultdict(int)
    for (timestamp,) in db.execute(select(SecurityEvent.timestamp).where(SecurityEvent.timestamp >= since)):
        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=timezone.utc)
        bucket_start = (timestamp.timestamp() // bucket_seconds) * bucket_seconds
        counts[bucket_start] += 1

    points: list[TimelinePoint] = []
    start = (since.timestamp() // bucket_seconds) * bucket_seconds
    end = (now.timestamp() // bucket_seconds) * bucket_seconds
    cursor = start
    while cursor <= end:
        points.append(
            TimelinePoint(timestamp=datetime.fromtimestamp(cursor, tz=timezone.utc), count=counts.get(cursor, 0))
        )
        cursor += bucket_seconds
    return points


@router.get("/top-ips", response_model=list[TopSourceIP])
def get_top_source_ips(db: Annotated[Session, Depends(get_db)], limit: int = Query(10, ge=1, le=50)) -> list[TopSourceIP]:
    rows = db.execute(
        select(SecurityEvent.source_ip, func.count())
        .where(SecurityEvent.source_ip.is_not(None))
        .group_by(SecurityEvent.source_ip)
        .order_by(func.count().desc())
        .limit(limit)
    ).all()

    results: list[TopSourceIP] = []
    for source_ip, event_count in rows:
        failed_logins = db.scalar(
            select(func.count())
            .select_from(SecurityEvent)
            .where(SecurityEvent.source_ip == source_ip, SecurityEvent.event_type == "AUTHENTICATION_FAILURE")
        ) or 0
        alerts = list(db.scalars(select(Alert).where(Alert.source_ip == source_ip)))
        results.append(
            TopSourceIP(
                source_ip=source_ip,
                event_count=event_count,
                failed_logins=failed_logins,
                alerts=len(alerts),
                risk_score=max((alert.risk_score for alert in alerts), default=0),
            )
        )
    return results
