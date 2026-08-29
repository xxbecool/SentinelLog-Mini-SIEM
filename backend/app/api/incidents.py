from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.alert import Alert
from app.models.incident import Incident
from app.schemas.common import PaginatedResponse
from app.schemas.enums import IncidentStatus, Severity
from app.schemas.incident import IncidentDetail, IncidentRead, IncidentUpdate

router = APIRouter(prefix="/incidents", tags=["incidents"])


@router.get("", response_model=PaginatedResponse[IncidentRead])
def list_incidents(
    db: Annotated[Session, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=200),
    severity: Severity | None = None,
    status: IncidentStatus | None = None,
) -> PaginatedResponse[IncidentRead]:
    query = select(Incident)
    if severity is not None:
        query = query.where(Incident.severity == severity.value)
    if status is not None:
        query = query.where(Incident.status == status.value)

    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    query = query.order_by(Incident.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    incidents = db.scalars(query).all()
    return PaginatedResponse(
        items=[IncidentRead.from_model(incident) for incident in incidents],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{incident_id}", response_model=IncidentDetail)
def get_incident(incident_id: str, db: Annotated[Session, Depends(get_db)]) -> IncidentDetail:
    incident = db.get(Incident, incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    rule_ids = sorted(
        {
            alert.rule_id
            for alert in db.scalars(select(Alert).where(Alert.incident_id == incident_id))
            if alert.rule_id
        }
    )
    return IncidentDetail.from_model_with_events(incident, rule_ids)


@router.patch("/{incident_id}", response_model=IncidentRead)
def update_incident(
    incident_id: str, payload: IncidentUpdate, db: Annotated[Session, Depends(get_db)]
) -> IncidentRead:
    incident = db.get(Incident, incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    if payload.status is not None:
        incident.status = payload.status.value
    if payload.notes is not None:
        incident.notes = payload.notes
    db.commit()
    db.refresh(incident)
    return IncidentRead.from_model(incident)
