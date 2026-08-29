from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.alert import Alert
from app.schemas.alert import AlertRead
from app.schemas.common import PaginatedResponse
from app.schemas.enums import Severity

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("", response_model=PaginatedResponse[AlertRead])
def list_alerts(
    db: Annotated[Session, Depends(get_db)],
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=200),
    severity: Severity | None = None,
    status: str | None = None,
    source_ip: str | None = None,
) -> PaginatedResponse[AlertRead]:
    query = select(Alert)
    if severity is not None:
        query = query.where(Alert.severity == severity.value)
    if status is not None:
        query = query.where(Alert.status == status)
    if source_ip is not None:
        query = query.where(Alert.source_ip == source_ip)

    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0
    query = query.order_by(Alert.timestamp.desc()).offset((page - 1) * page_size).limit(page_size)
    alerts = db.scalars(query).all()
    return PaginatedResponse(
        items=[AlertRead.from_model(alert) for alert in alerts], total=total, page=page, page_size=page_size
    )


@router.get("/{alert_id}", response_model=AlertRead)
def get_alert(alert_id: str, db: Annotated[Session, Depends(get_db)]) -> AlertRead:
    alert = db.get(Alert, alert_id)
    if alert is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    return AlertRead.from_model(alert)
