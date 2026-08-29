from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.enums import EventResult, EventType, Severity

if TYPE_CHECKING:
    from app.models.event import SecurityEvent


class SecurityEventBase(BaseModel):
    """Fields required to describe a normalized security event.

    This is the schema every log source is parsed into, whatever its original
    format (syslog line, JSON web log, firewall record, ...).
    """

    timestamp: datetime
    event_type: EventType
    source: str = Field(..., max_length=64, description="Log source, e.g. linux-auth, web-server")
    source_ip: str | None = Field(default=None, max_length=45)
    destination_ip: str | None = Field(default=None, max_length=45)
    source_port: int | None = Field(default=None, ge=0, le=65535)
    destination_port: int | None = Field(default=None, ge=0, le=65535)
    username: str | None = Field(default=None, max_length=128)
    action: str | None = Field(default=None, max_length=64)
    result: EventResult
    severity: Severity
    message: str | None = None
    raw_log: str | None = Field(default=None, description="The original, unparsed log line")
    metadata: dict[str, Any] | None = None


class SecurityEventRead(SecurityEventBase):
    id: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

    @classmethod
    def from_model(cls, event: "SecurityEvent") -> "SecurityEventRead":
        return cls(
            id=event.id,
            timestamp=event.timestamp,
            event_type=event.event_type,
            source=event.source,
            source_ip=event.source_ip,
            destination_ip=event.destination_ip,
            source_port=event.source_port,
            destination_port=event.destination_port,
            username=event.username,
            action=event.action,
            result=event.result,
            severity=event.severity,
            message=event.message,
            raw_log=event.raw_log,
            metadata=event.event_metadata,
            created_at=event.created_at,
        )
