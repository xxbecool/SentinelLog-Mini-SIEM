from datetime import datetime, timedelta, timezone

from app.models.alert import Alert
from app.models.detection_rule import DetectionRule
from app.models.event import SecurityEvent
from app.models.incident import Incident, incident_events
from app.models.log_source import LogSource

BASE_TIME = datetime(2026, 1, 12, 10, 0, 0, tzinfo=timezone.utc)


def _seed_incident_with_events(db_session) -> str:
    events = [
        SecurityEvent(
            id=f"evt-{i}",
            timestamp=BASE_TIME + timedelta(seconds=i * 30),
            event_type="AUTHENTICATION_FAILURE",
            source="linux-auth",
            source_ip="198.51.100.9",
            username="admin",
            result="FAILURE",
            severity="LOW",
            message="failed login",
        )
        for i in range(5)
    ]
    for event in events:
        db_session.add(event)
    db_session.flush()

    incident = Incident(
        id="INC-00001",
        title="Potential Brute Force",
        description="test incident",
        severity="HIGH",
        status="OPEN",
        source_ip="198.51.100.9",
        username="admin",
        risk_score=70,
    )
    db_session.add(incident)
    db_session.flush()
    for event in events:
        db_session.execute(incident_events.insert().values(incident_id=incident.id, event_id=event.id))

    alert = Alert(
        id="alert-1",
        rule_id="AUTH-BRUTE-001",
        severity="HIGH",
        title="Potential Brute Force",
        description="test alert",
        source_ip="198.51.100.9",
        username="admin",
        risk_score=70,
        status="OPEN",
        evidence={"event_ids": [e.id for e in events]},
        incident_id=incident.id,
    )
    db_session.add(alert)
    db_session.commit()
    return incident.id


class TestAlertsAPI:
    def test_list_and_get_alert(self, client, db_session):
        _seed_incident_with_events(db_session)

        list_response = client.get("/api/alerts")
        assert list_response.status_code == 200
        assert list_response.json()["total"] == 1

        get_response = client.get("/api/alerts/alert-1")
        assert get_response.status_code == 200
        assert get_response.json()["rule_id"] == "AUTH-BRUTE-001"

    def test_get_alert_not_found(self, client):
        assert client.get("/api/alerts/does-not-exist").status_code == 404


class TestIncidentsAPI:
    def test_list_and_get_incident_detail(self, client, db_session):
        incident_id = _seed_incident_with_events(db_session)

        list_response = client.get("/api/incidents")
        assert list_response.status_code == 200
        assert list_response.json()["total"] == 1

        detail_response = client.get(f"/api/incidents/{incident_id}")
        assert detail_response.status_code == 200
        body = detail_response.json()
        assert len(body["events"]) == 5
        assert "AUTH-BRUTE-001" in body["rule_ids"]

    def test_update_incident_status_and_notes(self, client, db_session):
        incident_id = _seed_incident_with_events(db_session)

        response = client.patch(
            f"/api/incidents/{incident_id}", json={"status": "INVESTIGATING", "notes": "looking into it"}
        )
        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "INVESTIGATING"
        assert body["notes"] == "looking into it"

    def test_update_incident_not_found(self, client):
        response = client.patch("/api/incidents/INC-99999", json={"status": "RESOLVED"})
        assert response.status_code == 404


class TestDetectionRulesAPI:
    def test_list_rules(self, client, db_session):
        db_session.add(
            DetectionRule(
                id="AUTH-BRUTE-001",
                name="Brute Force Detection",
                description="desc",
                threshold="5+/5min",
                severity="HIGH",
                enabled=True,
            )
        )
        db_session.commit()

        response = client.get("/api/detection-rules")
        assert response.status_code == 200
        assert response.json()[0]["id"] == "AUTH-BRUTE-001"

    def test_get_rule_not_found(self, client):
        assert client.get("/api/detection-rules/NOPE").status_code == 404


class TestIPAndUserAnalysis:
    def test_ip_analysis(self, client, db_session):
        _seed_incident_with_events(db_session)

        response = client.get("/api/ip/198.51.100.9")
        assert response.status_code == 200
        body = response.json()
        assert body["total_events"] == 5
        assert body["failed_logins"] == 5
        assert body["alerts"] == 1
        assert body["risk_score"] == 70
        assert len(body["incidents"]) == 1

    def test_user_analysis(self, client, db_session):
        _seed_incident_with_events(db_session)

        response = client.get("/api/users/admin")
        assert response.status_code == 200
        body = response.json()
        assert body["failed_logins"] == 5
        assert body["alerts"] == 1


class TestDashboardAPI:
    def test_summary(self, client, db_session):
        _seed_incident_with_events(db_session)

        response = client.get("/api/dashboard/summary")
        assert response.status_code == 200
        body = response.json()
        assert body["alerts"] == 1
        assert body["open_incidents"] == 1
        assert body["high_severity_alerts"] == 1

    def test_timeline_shape(self, client):
        response = client.get("/api/dashboard/timeline", params={"range": "24h"})
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_top_ips(self, client, db_session):
        _seed_incident_with_events(db_session)
        response = client.get("/api/dashboard/top-ips")
        assert response.status_code == 200
        ips = {row["source_ip"] for row in response.json()}
        assert "198.51.100.9" in ips


class TestLogSourcesAPI:
    def test_list_log_sources(self, client, db_session):
        db_session.add(LogSource(id="linux-auth", name="Linux Auth Server", type="authentication", status="ONLINE", events_received=5))
        db_session.commit()

        response = client.get("/api/log-sources")
        assert response.status_code == 200
        assert response.json()[0]["id"] == "linux-auth"


class TestSearchAPI:
    def test_search_by_ip(self, client, db_session):
        _seed_incident_with_events(db_session)

        response = client.get("/api/search", params={"q": "198.51.100.9"})
        assert response.status_code == 200
        body = response.json()
        assert len(body["events"]) > 0
        assert len(body["alerts"]) > 0
        assert len(body["incidents"]) > 0

    def test_search_requires_query(self, client):
        assert client.get("/api/search").status_code == 422


class TestDemoScenarioAPI:
    def test_list_scenarios(self, client):
        response = client.get("/api/demo/scenarios")
        assert response.status_code == 200
        ids = {s["id"] for s in response.json()}
        assert {"brute_force", "account_compromise", "multi_account", "web_scanning"} <= ids

    def test_run_brute_force_scenario_creates_alert(self, client):
        response = client.post("/api/demo/scenarios/brute_force/run")
        assert response.status_code == 200
        body = response.json()
        assert body["events_created"] == 7
        assert len(body["alerts"]) == 1
        assert body["alerts"][0]["rule_id"] == "AUTH-BRUTE-001"

    def test_run_unknown_scenario_404s(self, client):
        assert client.post("/api/demo/scenarios/not-a-scenario/run").status_code == 404
