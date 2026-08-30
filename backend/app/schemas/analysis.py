from datetime import datetime

from pydantic import BaseModel

from app.schemas.event import SecurityEventRead
from app.schemas.incident import IncidentRead


class IPAnalysis(BaseModel):
    ip: str
    total_events: int
    failed_logins: int
    successful_logins: int
    alerts: int
    risk_score: int
    usernames: list[str]
    sources: list[str]
    incidents: list[IncidentRead]
    recent_events: list[SecurityEventRead]


class UserAnalysis(BaseModel):
    username: str
    successful_logins: int
    failed_logins: int
    alerts: int
    last_activity: datetime | None
    source_ips: list[str]
    incidents: list[IncidentRead]
    recent_events: list[SecurityEventRead]
