"""Shared detection rule interface.

Each rule is a small, independently testable class that scans normalized
`SecurityEvent` rows for one specific suspicious pattern and returns zero or
more `Finding`s. A rule never writes to the database itself -- that's the
correlation engine's job (see correlation/engine.py), which turns a Finding
into an Alert, and, when it's backed by more than one event, an Incident.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from sqlalchemy.orm import Session


@dataclass
class Finding:
    rule_id: str
    title: str
    severity: str
    description: str
    risk_score: int
    event_ids: list[str]
    source_ip: str | None = None
    username: str | None = None
    evidence: dict[str, Any] = field(default_factory=dict)


class DetectionRule(ABC):
    id: str
    name: str
    description: str
    threshold: str
    severity: str

    @abstractmethod
    def evaluate(self, db: Session, *, since: datetime | None = None) -> list[Finding]:
        """Scan events (optionally restricted to `timestamp >= since`) and
        return one Finding per match. Must return an empty list, never raise,
        when nothing in scope matches."""
