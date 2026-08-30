import uuid
from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


def _new_id() -> str:
    return str(uuid.uuid4())


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Alert(Base):
    """The output of one detection rule firing against one or more events.

    `evidence` carries whatever the rule used to make its decision (matched
    event IDs, counts, thresholds) so an analyst -- or this project's UI --
    can show exactly why the alert fired, not just that it did.
    """

    __tablename__ = "alerts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_id)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)
    rule_id: Mapped[str | None] = mapped_column(String(64), ForeignKey("detection_rules.id"), nullable=True)
    severity: Mapped[str] = mapped_column(String(16), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_ip: Mapped[str | None] = mapped_column(String(45), nullable=True)
    username: Mapped[str | None] = mapped_column(String(128), nullable=True)
    risk_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="OPEN", nullable=False)
    evidence: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    # Not in the original section-30 schema; an additive, nullable link so the
    # UI can show "alerts belonging to this incident" without a join table.
    incident_id: Mapped[str | None] = mapped_column(
        String(32), ForeignKey("incidents.id"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)
