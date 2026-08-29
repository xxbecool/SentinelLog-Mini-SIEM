from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.event import SecurityEvent
from app.schemas.common import PaginatedResponse
from app.schemas.enums import EventResult, EventType, Severity
from app.schemas.event import SecurityEventRead

router = APIRouter(prefix="/events", tags=["events"])


@router.get("", response_model=PaginatedResponse[SecurityEventRead])
def list_events(
    db: Annotated[Session, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=200),
    event_type: EventType | None = None,
    severity: Severity | None = None,
    result: EventResult | None = None,
    source_ip: str | None = None,
    username: str | None = None,
    sort: str = Query("desc", pattern="^(asc|desc)$", description="Sort by timestamp"),
) -> PaginatedResponse[SecurityEventRead]:
    """List normalized security events with basic filtering, sorting and pagination.

    Log ingestion (POST /api/logs) lands in Phase 2 -- for now this reads whatever
    has been written to the security_events table directly.
    """
    query = select(SecurityEvent)
    if event_type is not None:
        query = query.where(SecurityEvent.event_type == event_type.value)
    if severity is not None:
        query = query.where(SecurityEvent.severity == severity.value)
    if result is not None:
        query = query.where(SecurityEvent.result == result.value)
    if source_ip is not None:
        query = query.where(SecurityEvent.source_ip == source_ip)
    if username is not None:
        query = query.where(SecurityEvent.username == username)

    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0

    order_column = SecurityEvent.timestamp.desc() if sort == "desc" else SecurityEvent.timestamp.asc()
    query = query.order_by(order_column).offset((page - 1) * page_size).limit(page_size)

    events = db.scalars(query).all()
    return PaginatedResponse(
        items=[SecurityEventRead.from_model(event) for event in events],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{event_id}", response_model=SecurityEventRead)
def get_event(event_id: str, db: Annotated[Session, Depends(get_db)]) -> SecurityEventRead:
    event = db.get(SecurityEvent, event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="Event not found")
    return SecurityEventRead.from_model(event)
