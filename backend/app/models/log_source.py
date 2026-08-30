from datetime import datetime

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class LogSource(Base):
    """Inventory of where events come from, and whether they're still sending data."""

    __tablename__ = "log_sources"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    type: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(16), default="OFFLINE", nullable=False)
    events_received: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_event: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
