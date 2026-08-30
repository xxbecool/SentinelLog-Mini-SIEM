"""Shared parser interface.

Parsers are deliberately framework-free: no FastAPI, no SQLAlchemy. Each one
turns a single raw log line into a `ParsedEvent`, or returns `None` if the
line doesn't match anything it understands. Whatever calls a parser (today,
the demo generator; in a real deployment, a log-shipping ingestion path) is
responsible for turning a `ParsedEvent` into a `SecurityEvent` row.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class ParsedEvent:
    timestamp: datetime
    event_type: str
    source: str
    result: str
    severity: str
    source_ip: str | None = None
    destination_ip: str | None = None
    source_port: int | None = None
    destination_port: int | None = None
    username: str | None = None
    action: str | None = None
    message: str | None = None
    raw_log: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


class LogParser(ABC):
    """Interface every source-specific parser implements."""

    source_name: str

    @abstractmethod
    def parse(self, line: str, *, timestamp: datetime | None = None) -> ParsedEvent | None:
        """Parse one raw log line.

        `timestamp` lets a caller override/supply the event time (used by the
        demo generator, which scripts exact timestamps for scenarios) when the
        raw line itself has no parseable timestamp, or when the caller wants
        to control it regardless. Returns None for a line the parser doesn't
        recognize -- never raises on malformed input.
        """
