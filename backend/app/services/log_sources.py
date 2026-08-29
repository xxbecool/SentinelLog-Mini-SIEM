from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.log_source import LogSource

# Friendly name/type for known sources. An ingestion request naming a source
# outside this map still works -- it's registered on the fly with a generic
# "Custom Source" label instead of being rejected.
KNOWN_SOURCES: dict[str, tuple[str, str]] = {
    "linux-auth": ("Linux Auth Server", "authentication"),
    "web-server": ("Web Server", "web"),
    "firewall": ("Firewall", "network"),
    "application-server": ("Application Server", "application"),
    "demo-generator": ("Demo Generator", "synthetic"),
}


def touch_log_source(db: Session, *, source_id: str, event_time: datetime) -> None:
    """Record that one more event arrived from `source_id`, registering it on
    first sight. Called on every ingested event so the Log Sources page
    reflects live counts."""
    log_source = db.get(LogSource, source_id)
    if log_source is None:
        name, source_type = KNOWN_SOURCES.get(source_id, (source_id, "custom"))
        log_source = LogSource(id=source_id, name=name, type=source_type, status="ONLINE", events_received=0)
        db.add(log_source)
        # A pending (never-flushed) object with a manually assigned PK isn't
        # visible to db.get() yet -- flush now so repeated calls in the same
        # transaction (e.g. seeding a batch of events for this source) see it
        # instead of each inserting a duplicate row.
        db.flush()

    log_source.events_received += 1
    log_source.status = "ONLINE"
    # SQLite doesn't preserve tzinfo on round-trip, so a value read back from
    # it comes back naive even though it was written as UTC-aware.
    if log_source.last_event is None or _as_utc(event_time) > _as_utc(log_source.last_event):
        log_source.last_event = event_time


def _as_utc(value: datetime) -> datetime:
    return value if value.tzinfo is not None else value.replace(tzinfo=timezone.utc)
