import random
from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.event import SecurityEvent
from app.schemas.alert import AlertRead
from app.services.log_sources import touch_log_source
from correlation.engine import run_all_rules
from demo.scenarios import (
    SCENARIOS,
    account_compromise_scenario,
    brute_force_scenario,
    multi_account_scenario,
    web_scanning_scenario,
)
from parsers.base import ParsedEvent

router = APIRouter(prefix="/demo", tags=["demo"])

_ATTACKER_PREFIXES = ["198.51.100", "192.0.2"]
_TARGET_USERNAMES = ["admin", "root", "administrator", "backup", "test"]
_NORMAL_USERNAMES = ["alice", "bob", "carol", "dave", "erin", "frank", "grace", "heidi"]


class ScenarioInfo(BaseModel):
    id: str
    title: str
    description: str
    rule_id: str


class ScenarioRunResult(BaseModel):
    scenario_id: str
    events_created: int
    alerts: list[AlertRead]


def _random_ip() -> str:
    prefix = random.choice(_ATTACKER_PREFIXES)
    return f"{prefix}.{random.randint(1, 254)}"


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


@router.get("/scenarios", response_model=list[ScenarioInfo])
def list_scenarios() -> list[ScenarioInfo]:
    return [ScenarioInfo(id=key, **value) for key, value in SCENARIOS.items()]


@router.post("/scenarios/{scenario_id}/run", response_model=ScenarioRunResult)
def run_scenario(scenario_id: str, db: Annotated[Session, Depends(get_db)]) -> ScenarioRunResult:
    """Injects one fresh instance of a named, simulated security scenario and
    runs detection immediately, so a recruiter can trigger an attack pattern
    on demand and watch the resulting alert/incident appear."""
    if scenario_id not in SCENARIOS:
        raise HTTPException(status_code=404, detail="Unknown scenario")

    now = datetime.now(timezone.utc)
    ip = _random_ip()

    if scenario_id == "brute_force":
        parsed = brute_force_scenario(source_ip=ip, username=random.choice(_TARGET_USERNAMES), start_time=now)
    elif scenario_id == "account_compromise":
        username = f"{random.choice(_TARGET_USERNAMES)}{random.randint(1, 999)}"
        parsed = account_compromise_scenario(source_ip=ip, username=username, start_time=now)
    elif scenario_id == "multi_account":
        usernames = random.sample(_NORMAL_USERNAMES, k=6) + ["admin", "root"]
        parsed = multi_account_scenario(source_ip=ip, usernames=usernames, start_time=now)
    else:
        parsed = web_scanning_scenario(source_ip=ip, start_time=now)

    events = [_to_security_event(p) for p in parsed]
    db.add_all(events)
    for event in events:
        touch_log_source(db, source_id=event.source, event_time=event.timestamp)
    db.commit()

    alerts = run_all_rules(db, since=events[0].timestamp)

    return ScenarioRunResult(
        scenario_id=scenario_id,
        events_created=len(events),
        alerts=[AlertRead.from_model(alert) for alert in alerts],
    )
