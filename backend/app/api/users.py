from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.alert import Alert
from app.models.event import SecurityEvent
from app.models.incident import Incident
from app.schemas.analysis import UserAnalysis
from app.schemas.event import SecurityEventRead
from app.schemas.incident import IncidentRead

router = APIRouter(prefix="/users", tags=["user-analysis"])


@router.get("/{username}", response_model=UserAnalysis)
def get_user_analysis(
    username: str, db: Annotated[Session, Depends(get_db)], limit: int = Query(50, ge=1, le=500)
) -> UserAnalysis:
    base = select(SecurityEvent).where(SecurityEvent.username == username)

    successful_logins = (
        db.scalar(
            select(func.count()).select_from(
                base.where(SecurityEvent.event_type == "AUTHENTICATION_SUCCESS").subquery()
            )
        )
        or 0
    )
    failed_logins = (
        db.scalar(
            select(func.count()).select_from(
                base.where(SecurityEvent.event_type == "AUTHENTICATION_FAILURE").subquery()
            )
        )
        or 0
    )

    last_activity = db.scalar(
        select(func.max(SecurityEvent.timestamp)).where(SecurityEvent.username == username)
    )

    alerts_count = db.scalar(select(func.count()).select_from(select(Alert).where(Alert.username == username).subquery())) or 0

    source_ips = sorted(
        {
            row[0]
            for row in db.execute(
                select(SecurityEvent.source_ip).where(
                    SecurityEvent.username == username, SecurityEvent.source_ip.is_not(None)
                )
            )
        }
    )

    incidents = db.scalars(
        select(Incident).where(Incident.username == username).order_by(Incident.created_at.desc())
    ).all()
    recent_events = db.scalars(
        select(SecurityEvent)
        .where(SecurityEvent.username == username)
        .order_by(SecurityEvent.timestamp.desc())
        .limit(limit)
    ).all()

    return UserAnalysis(
        username=username,
        successful_logins=successful_logins,
        failed_logins=failed_logins,
        alerts=alerts_count,
        last_activity=last_activity,
        source_ips=source_ips,
        incidents=[IncidentRead.from_model(incident) for incident in incidents],
        recent_events=[SecurityEventRead.from_model(event) for event in recent_events],
    )
