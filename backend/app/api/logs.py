from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import require_api_key
from app.database import get_db
from app.models.event import SecurityEvent
from app.schemas.event import SecurityEventBase, SecurityEventRead
from app.services.log_sources import touch_log_source
from correlation.engine import run_all_rules

router = APIRouter(prefix="/logs", tags=["ingestion"])

# How far back to scan on each ingest. Keeps real-time detection fast; a full
# historical scan (since=None) only happens once, right after demo seeding.
DETECTION_LOOKBACK = timedelta(minutes=15)


@router.post("", response_model=SecurityEventRead, status_code=status.HTTP_201_CREATED)
def ingest_log(
    payload: SecurityEventBase,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[None, Depends(require_api_key)],
) -> SecurityEventRead:
    """Accepts one structured security event, normalizes it into a
    SecurityEvent row, and runs the detection engine over the surrounding
    time window so alerts/incidents appear immediately."""
    event = SecurityEvent(
        timestamp=payload.timestamp,
        event_type=payload.event_type.value,
        source=payload.source,
        source_ip=payload.source_ip,
        destination_ip=payload.destination_ip,
        source_port=payload.source_port,
        destination_port=payload.destination_port,
        username=payload.username,
        action=payload.action,
        result=payload.result.value,
        severity=payload.severity.value,
        message=payload.message,
        raw_log=payload.raw_log,
        event_metadata=payload.metadata,
    )
    db.add(event)
    touch_log_source(db, source_id=payload.source, event_time=payload.timestamp)
    db.commit()
    db.refresh(event)

    run_all_rules(db, since=event.timestamp - DETECTION_LOOKBACK)

    return SecurityEventRead.from_model(event)
