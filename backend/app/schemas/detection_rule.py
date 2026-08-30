from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict

from app.schemas.enums import Severity

if TYPE_CHECKING:
    from app.models.detection_rule import DetectionRule


class DetectionRuleRead(BaseModel):
    id: str
    name: str
    description: str | None
    threshold: str | None
    severity: Severity
    enabled: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

    @classmethod
    def from_model(cls, rule: "DetectionRule") -> "DetectionRuleRead":
        return cls.model_validate(rule)
