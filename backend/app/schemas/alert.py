from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel, ConfigDict

from app.schemas.enums import Severity

if TYPE_CHECKING:
    from app.models.alert import Alert


class AlertRead(BaseModel):
    id: str
    timestamp: datetime
    rule_id: str | None
    severity: Severity
    title: str
    description: str | None
    source_ip: str | None
    username: str | None
    risk_score: int
    status: str
    evidence: dict[str, Any] | None
    incident_id: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

    @classmethod
    def from_model(cls, alert: "Alert") -> "AlertRead":
        return cls(
            id=alert.id,
            timestamp=alert.timestamp,
            rule_id=alert.rule_id,
            severity=alert.severity,
            title=alert.title,
            description=alert.description,
            source_ip=alert.source_ip,
            username=alert.username,
            risk_score=alert.risk_score,
            status=alert.status,
            evidence=alert.evidence,
            incident_id=alert.incident_id,
            created_at=alert.created_at,
        )
