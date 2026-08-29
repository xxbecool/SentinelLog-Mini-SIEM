from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.alert import Alert
from app.models.event import SecurityEvent
from app.models.incident import Incident
from app.schemas.alert import AlertRead
from app.schemas.event import SecurityEventRead
from app.schemas.incident import IncidentRead
from app.schemas.search import SearchResults

router = APIRouter(tags=["search"])


@router.get("/search", response_model=SearchResults)
def search(
    db: Annotated[Session, Depends(get_db)], q: str = Query(..., min_length=1), limit: int = Query(10, ge=1, le=50)
) -> SearchResults:
    """Global search across events, alerts, and incidents by IP, username,
    ID, detection rule, or message text."""
    like = f"%{q}%"

    events = db.scalars(
        select(SecurityEvent)
        .where(
            or_(
                SecurityEvent.id == q,
                SecurityEvent.source_ip.ilike(like),
                SecurityEvent.username.ilike(like),
                SecurityEvent.message.ilike(like),
            )
        )
        .order_by(SecurityEvent.timestamp.desc())
        .limit(limit)
    ).all()

    alerts = db.scalars(
        select(Alert)
        .where(
            or_(
                Alert.id == q,
                Alert.source_ip.ilike(like),
                Alert.username.ilike(like),
                Alert.title.ilike(like),
                Alert.rule_id.ilike(like),
            )
        )
        .order_by(Alert.timestamp.desc())
        .limit(limit)
    ).all()

    incidents = db.scalars(
        select(Incident)
        .where(
            or_(
                Incident.id.ilike(like),
                Incident.source_ip.ilike(like),
                Incident.username.ilike(like),
                Incident.title.ilike(like),
            )
        )
        .order_by(Incident.created_at.desc())
        .limit(limit)
    ).all()

    return SearchResults(
        query=q,
        events=[SecurityEventRead.from_model(event) for event in events],
        alerts=[AlertRead.from_model(alert) for alert in alerts],
        incidents=[IncidentRead.from_model(incident) for incident in incidents],
    )
