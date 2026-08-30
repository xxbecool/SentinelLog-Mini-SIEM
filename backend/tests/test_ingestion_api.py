from app.config import get_settings

API_KEY_HEADER = {"X-API-Key": get_settings().api_secret}

VALID_PAYLOAD = {
    "timestamp": "2026-01-12T10:32:15Z",
    "event_type": "AUTHENTICATION_FAILURE",
    "source": "linux-auth",
    "source_ip": "198.51.100.20",
    "username": "admin",
    "action": "ssh_login",
    "result": "FAILURE",
    "severity": "LOW",
    "message": "Failed password for admin",
    "raw_log": "Failed password for admin from 198.51.100.20 port 4444 ssh2",
}


def test_ingest_requires_api_key(client):
    response = client.post("/api/logs", json=VALID_PAYLOAD)
    assert response.status_code == 401


def test_ingest_rejects_wrong_api_key(client):
    response = client.post("/api/logs", json=VALID_PAYLOAD, headers={"X-API-Key": "wrong-key"})
    assert response.status_code == 401


def test_ingest_valid_payload(client):
    response = client.post("/api/logs", json=VALID_PAYLOAD, headers=API_KEY_HEADER)
    assert response.status_code == 201
    body = response.json()
    assert body["username"] == "admin"
    assert body["source_ip"] == "198.51.100.20"

    get_response = client.get(f"/api/events/{body['id']}")
    assert get_response.status_code == 200


def test_ingest_invalid_payload_rejected(client):
    bad_payload = dict(VALID_PAYLOAD)
    bad_payload["severity"] = "NOT_A_REAL_SEVERITY"
    response = client.post("/api/logs", json=bad_payload, headers=API_KEY_HEADER)
    assert response.status_code == 422


def test_ingest_triggers_detection(client):
    for i in range(5):
        payload = dict(VALID_PAYLOAD)
        payload["timestamp"] = f"2026-01-12T10:0{i}:00Z"
        payload["source_ip"] = "203.0.113.66"
        client.post("/api/logs", json=payload, headers=API_KEY_HEADER)

    alerts_response = client.get("/api/alerts", params={"source_ip": "203.0.113.66"})
    assert alerts_response.status_code == 200
    body = alerts_response.json()
    assert body["total"] == 1
    assert body["items"][0]["rule_id"] == "AUTH-BRUTE-001"
