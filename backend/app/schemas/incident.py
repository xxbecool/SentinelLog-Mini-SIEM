from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.enums import IncidentStatus, Severity
from app.schemas.event import SecurityEventRead

if TYPE_CHECKING:
    from app.models.incident import Incident


class IncidentRead(BaseModel):
    id: str
    created_at: datetime
    updated_at: datetime
    title: str
    description: str | None
    severity: Severity
    status: IncidentStatus
    source_ip: str | None
    username: str | None
    risk_score: int
    notes: str | None

    model_config = ConfigDict(from_attributes=True)

    @classmethod
    def from_model(cls, incident: "Incident") -> "IncidentRead":
        return cls(
            id=incident.id,
            created_at=incident.created_at,
            updated_at=incident.updated_at,
            title=incident.title,
            description=incident.description,
            severity=incident.severity,
            status=incident.status,
            source_ip=incident.source_ip,
            username=incident.username,
            risk_score=incident.risk_score,
            notes=incident.notes,
        )


class IncidentDetail(IncidentRead):
    """Incident plus everything the investigation page needs: the timeline of
    correlated events, and the alert(s)/rule(s) that produced it."""

    events: list[SecurityEventRead]
    rule_ids: list[str]

    @classmethod
    def from_model_with_events(cls, incident: "Incident", rule_ids: list[str]) -> "IncidentDetail":
        base = IncidentRead.from_model(incident)
        return cls(
            **base.model_dump(),
            events=[SecurityEventRead.from_model(event) for event in incident.events],
            rule_ids=rule_ids,
        )


class IncidentUpdate(BaseModel):
    status: IncidentStatus | None = None
    notes: str | None = Field(default=None, max_length=10_000)
