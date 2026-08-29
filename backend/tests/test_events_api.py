from datetime import datetime, timezone

from app.models.event import SecurityEvent


def _make_event(**overrides) -> SecurityEvent:
    defaults = dict(
        id=overrides.pop("id", "11111111-1111-1111-1111-111111111111"),
        timestamp=datetime.now(timezone.utc),
        event_type="AUTHENTICATION_FAILURE",
        source="linux-auth",
        source_ip="192.168.1.50",
        username="admin",
        result="FAILURE",
        severity="MEDIUM",
        message="Failed password for admin",
        raw_log="Failed password for admin from 192.168.1.50 port 51515 ssh2",
    )
    defaults.update(overrides)
    return SecurityEvent(**defaults)


def test_list_events_empty(client):
    response = client.get("/api/events")
    assert response.status_code == 200
    assert response.json() == {"items": [], "total": 0, "page": 1, "page_size": 25}


def test_list_and_get_event(client, db_session):
    event = _make_event()
    db_session.add(event)
    db_session.commit()

    list_response = client.get("/api/events")
    assert list_response.status_code == 200
    body = list_response.json()
    assert body["total"] == 1
    assert body["items"][0]["username"] == "admin"
    assert body["items"][0]["raw_log"].startswith("Failed password")

    get_response = client.get(f"/api/events/{event.id}")
    assert get_response.status_code == 200
    assert get_response.json()["source_ip"] == "192.168.1.50"


def test_get_event_not_found(client):
    response = client.get("/api/events/does-not-exist")
    assert response.status_code == 404


def test_filter_by_severity(client, db_session):
    db_session.add(_make_event(id="event-a", severity="HIGH"))
    db_session.add(_make_event(id="event-b", severity="LOW"))
    db_session.commit()

    response = client.get("/api/events", params={"severity": "HIGH"})
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["severity"] == "HIGH"


def test_pagination(client, db_session):
    for i in range(5):
        db_session.add(_make_event(id=f"event-{i}"))
    db_session.commit()

    response = client.get("/api/events", params={"page": 1, "page_size": 2})
    body = response.json()
    assert body["total"] == 5
    assert len(body["items"]) == 2
    assert body["page"] == 1
    assert body["page_size"] == 2


def test_invalid_severity_rejected(client):
    response = client.get("/api/events", params={"severity": "NOT_A_SEVERITY"})
    assert response.status_code == 422
