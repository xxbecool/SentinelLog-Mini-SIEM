from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict

if TYPE_CHECKING:
    from app.models.log_source import LogSource


class LogSourceRead(BaseModel):
    id: str
    name: str
    type: str
    status: str
    events_received: int
    last_event: datetime | None

    model_config = ConfigDict(from_attributes=True)

    @classmethod
    def from_model(cls, source: "LogSource") -> "LogSourceRead":
        return cls.model_validate(source)
