from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.alert import Alert
from app.models.event import SecurityEvent
from app.models.incident import Incident
from app.schemas.analysis import IPAnalysis
from app.schemas.event import SecurityEventRead
from app.schemas.incident import IncidentRead

router = APIRouter(prefix="/ip", tags=["ip-analysis"])


@router.get("/{ip}", response_model=IPAnalysis)
def get_ip_analysis(ip: str, db: Annotated[Session, Depends(get_db)], limit: int = Query(50, ge=1, le=500)) -> IPAnalysis:
    """Everything known about one source IP: volume, auth outcomes, alerts,
    a rule-based risk score, and the incidents/events it's tied to."""
    base = select(SecurityEvent).where(SecurityEvent.source_ip == ip)

    total_events = db.scalar(select(func.count()).select_from(base.subquery())) or 0
    failed_logins = (
        db.scalar(
            select(func.count()).select_from(
                base.where(SecurityEvent.event_type == "AUTHENTICATION_FAILURE").subquery()
            )
        )
        or 0
    )
    successful_logins = (
        db.scalar(
            select(func.count()).select_from(
                base.where(SecurityEvent.event_type == "AUTHENTICATION_SUCCESS").subquery()
            )
        )
        or 0
    )

    alerts = list(db.scalars(select(Alert).where(Alert.source_ip == ip)))
    risk_score = max((alert.risk_score for alert in alerts), default=0)

    usernames = sorted(
        {
            row[0]
            for row in db.execute(
                select(SecurityEvent.username).where(
                    SecurityEvent.source_ip == ip, SecurityEvent.username.is_not(None)
                )
            )
        }
    )
    sources = sorted({row[0] for row in db.execute(select(SecurityEvent.source).where(SecurityEvent.source_ip == ip))})

    incidents = db.scalars(
        select(Incident).where(Incident.source_ip == ip).order_by(Incident.created_at.desc())
    ).all()
    recent_events = db.scalars(
        select(SecurityEvent).where(SecurityEvent.source_ip == ip).order_by(SecurityEvent.timestamp.desc()).limit(limit)
    ).all()

    return IPAnalysis(
        ip=ip,
        total_events=total_events,
        failed_logins=failed_logins,
        successful_logins=successful_logins,
        alerts=len(alerts),
        risk_score=risk_score,
        usernames=usernames,
        sources=sources,
        incidents=[IncidentRead.from_model(incident) for incident in incidents],
        recent_events=[SecurityEventRead.from_model(event) for event in recent_events],
    )
