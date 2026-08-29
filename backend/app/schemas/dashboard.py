from datetime import datetime

from pydantic import BaseModel


class DashboardSummary(BaseModel):
    events_today: int
    alerts: int
    open_incidents: int
    high_severity_alerts: int
    critical_severity_alerts: int
    severity_distribution: dict[str, int]


class TimelinePoint(BaseModel):
    timestamp: datetime
    count: int


class TopSourceIP(BaseModel):
    source_ip: str
    event_count: int
    failed_logins: int
    alerts: int
    risk_score: int
