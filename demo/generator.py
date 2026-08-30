"""Synthetic demo dataset generator.

Populates a coherent baseline of "normal" activity (logins, logouts, routine
web/application traffic) plus repeated instances of the four named attack
scenarios (see scenarios.py), then runs the full detection + correlation
pipeline once so the dashboard has alerts and incidents to show immediately.

Every IP address here comes from an address block reserved for
documentation/example use (RFC 5737, RFC 1918) -- nothing points at real
infrastructure. Every event is clearly synthetic; see the root README's Demo
Mode section.

Run with (from the repo root):
    PYTHONPATH=backend:. python -m demo.generator
"""

import random
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.database import Base, SessionLocal, engine
from app.models.event import SecurityEvent
from app.models.log_source import LogSource
from app.services.detection_rules_sync import sync_detection_rules
from app.services.log_sources import KNOWN_SOURCES, touch_log_source
from correlation.engine import run_all_rules
from demo.scenarios import (
    account_compromise_scenario,
    brute_force_scenario,
    multi_account_scenario,
    web_scanning_scenario,
)
from parsers.base import ParsedEvent

random.seed(42)

NORMAL_USERNAMES = [
    "alice", "bob", "carol", "dave", "erin", "frank", "grace", "heidi",
    "ivan", "judy", "mallory", "oscar", "peggy", "trent", "victor",
]
SENSITIVE_USERNAMES = ["admin", "root", "svc-backup", "deploy"]
ATTACK_TARGET_USERNAMES = ["admin", "root", "administrator", "backup", "test"]

# RFC 1918 (private) for internal traffic; RFC 5737 (documentation-reserved,
# never routable) for everything meant to look like it's from the internet.
INTERNAL_IP_PREFIXES = [f"10.20.{octet}" for octet in range(1, 6)]
NORMAL_WEB_IP_PREFIX = "203.0.113"
ATTACKER_IP_PREFIXES = ["198.51.100", "192.0.2"]

WEB_PATHS_NORMAL = ["/", "/login", "/dashboard", "/api/v1/status", "/static/app.js", "/about"]

BASELINE_DAYS = 7
BASELINE_SESSIONS_PER_USER_PER_DAY = 3
BASELINE_WEB_REQUESTS = 7000
BASELINE_APP_EVENTS = 2000

SCENARIO_COUNTS = {
    "brute_force": 20,
    "account_compromise": 30,
    "multi_account": 20,
    "web_scanning": 20,
}


def _random_ip(prefix: str) -> str:
    return f"{prefix}.{random.randint(1, 254)}"


def _random_time_in_last(days: int) -> datetime:
    now = datetime.now(timezone.utc)
    return now - timedelta(seconds=random.randint(0, days * 86400))


def _to_security_event(parsed: ParsedEvent) -> SecurityEvent:
    return SecurityEvent(
        timestamp=parsed.timestamp,
        event_type=parsed.event_type,
        source=parsed.source,
        source_ip=parsed.source_ip,
        destination_ip=parsed.destination_ip,
        source_port=parsed.source_port,
        destination_port=parsed.destination_port,
        username=parsed.username,
        action=parsed.action,
        result=parsed.result,
        severity=parsed.severity,
        message=parsed.message,
        raw_log=parsed.raw_log,
        event_metadata=parsed.metadata,
    )


def _generate_baseline() -> list[SecurityEvent]:
    events: list[SecurityEvent] = []

    for username in NORMAL_USERNAMES:
        for _ in range(BASELINE_DAYS * BASELINE_SESSIONS_PER_USER_PER_DAY):
            ip = _random_ip(random.choice(INTERNAL_IP_PREFIXES))
            login_ts = _random_time_in_last(BASELINE_DAYS)
            events.append(
                SecurityEvent(
                    timestamp=login_ts,
                    event_type="AUTHENTICATION_SUCCESS",
                    source="linux-auth",
                    source_ip=ip,
                    username=username,
                    action="ssh_login",
                    result="SUCCESS",
                    severity="INFORMATIONAL",
                    message=f"Accepted password for {username}",
                    raw_log=f"Accepted password for {username} from {ip} port {random.randint(30000, 60000)} ssh2",
                    event_metadata={"protocol": "ssh"},
                )
            )
            if random.random() < 0.7:
                logout_ts = login_ts + timedelta(minutes=random.randint(5, 240))
                events.append(
                    SecurityEvent(
                        timestamp=logout_ts,
                        event_type="LOGOUT",
                        source="linux-auth",
                        source_ip=ip,
                        username=username,
                        action="ssh_logout",
                        result="SUCCESS",
                        severity="INFORMATIONAL",
                        message=f"Session closed for {username}",
                        raw_log=f"Received disconnect from {ip}: session closed for {username}",
                        event_metadata={"protocol": "ssh"},
                    )
                )

    for _ in range(BASELINE_WEB_REQUESTS):
        ip = _random_ip(NORMAL_WEB_IP_PREFIX)
        ts = _random_time_in_last(BASELINE_DAYS)
        path = random.choice(WEB_PATHS_NORMAL)
        status = random.choices([200, 200, 200, 304, 404], weights=[70, 10, 10, 5, 5])[0]
        events.append(
            SecurityEvent(
                timestamp=ts,
                event_type="WEB_REQUEST",
                source="web-server",
                source_ip=ip,
                action="GET",
                result="SUCCESS" if status < 400 else "FAILURE",
                severity="INFORMATIONAL" if status < 400 else "LOW",
                message=f"GET {path} -> {status}",
                raw_log=f'{ip} - - [{ts.strftime("%d/%b/%Y:%H:%M:%S %z")}] "GET {path} HTTP/1.1" {status} 512',
                event_metadata={"path": path, "status": status},
            )
        )

    for _ in range(BASELINE_APP_EVENTS):
        username = random.choice(NORMAL_USERNAMES)
        ts = _random_time_in_last(BASELINE_DAYS)
        record_id = random.randint(1, 9999)
        events.append(
            SecurityEvent(
                timestamp=ts,
                event_type="APPLICATION_EVENT",
                source="application-server",
                username=username,
                action="record_view",
                result="SUCCESS",
                severity="INFORMATIONAL",
                message=f"{username} viewed a record",
                raw_log=f"{ts.isoformat()} INFO {username} accessed /records/{record_id}",
                event_metadata={"record_id": record_id},
            )
        )

    return events


def _generate_attacks() -> list[SecurityEvent]:
    events: list[SecurityEvent] = []

    for _ in range(SCENARIO_COUNTS["brute_force"]):
        ip = _random_ip(random.choice(ATTACKER_IP_PREFIXES))
        username = random.choice(ATTACK_TARGET_USERNAMES)
        start = _random_time_in_last(BASELINE_DAYS)
        events.extend(
            _to_security_event(p) for p in brute_force_scenario(source_ip=ip, username=username, start_time=start)
        )

    for _ in range(SCENARIO_COUNTS["account_compromise"]):
        ip = _random_ip(random.choice(ATTACKER_IP_PREFIXES))
        username = f"{random.choice(ATTACK_TARGET_USERNAMES)}{random.randint(1, 999)}"
        start = _random_time_in_last(BASELINE_DAYS)
        events.extend(
            _to_security_event(p)
            for p in account_compromise_scenario(source_ip=ip, username=username, start_time=start)
        )

    for _ in range(SCENARIO_COUNTS["multi_account"]):
        ip = _random_ip(random.choice(ATTACKER_IP_PREFIXES))
        usernames = random.sample(NORMAL_USERNAMES + SENSITIVE_USERNAMES, k=8)
        start = _random_time_in_last(BASELINE_DAYS)
        events.extend(
            _to_security_event(p) for p in multi_account_scenario(source_ip=ip, usernames=usernames, start_time=start)
        )

    for _ in range(SCENARIO_COUNTS["web_scanning"]):
        ip = _random_ip(random.choice(ATTACKER_IP_PREFIXES))
        start = _random_time_in_last(BASELINE_DAYS)
        events.extend(_to_security_event(p) for p in web_scanning_scenario(source_ip=ip, start_time=start))

    return events


def _register_log_sources(db: Session) -> None:
    for source_id, (name, source_type) in KNOWN_SOURCES.items():
        if db.get(LogSource, source_id) is None:
            db.add(LogSource(id=source_id, name=name, type=source_type, status="ONLINE", events_received=0))
    db.commit()


def generate(db: Session) -> None:
    events = _generate_baseline() + _generate_attacks()
    events.sort(key=lambda event: event.timestamp)

    print(f"Inserting {len(events)} synthetic events...")
    _register_log_sources(db)

    batch_size = 500
    for start in range(0, len(events), batch_size):
        batch = events[start : start + batch_size]
        db.add_all(batch)
        for event in batch:
            touch_log_source(db, source_id=event.source, event_time=event.timestamp)
        db.commit()

    print("Syncing detection rule catalog...")
    sync_detection_rules(db)

    print("Running full detection + correlation scan...")
    alerts = run_all_rules(db, since=None)
    print(f"Done: {len(events)} events, {len(alerts)} alerts generated.")


def main() -> None:
    # A no-op against a Postgres DB that already ran database/migrations/0001_init.sql
    # (create_all skips existing tables); lets this also run standalone against SQLite.
    Base.metadata.create_all(engine)
    db = SessionLocal()
    try:
        generate(db)
    finally:
        db.close()


if __name__ == "__main__":
    main()
