"""Predefined, on-demand attack scenarios -- scripted event sequences that
reliably trigger a specific detection rule. Used both by the bulk dataset
generator (`generator.py`) and by the scenario-launcher API
(`backend/app/api/demo.py`) so a recruiter can trigger one on demand and see
exactly what it produces.

Every event produced here is clearly synthetic (see the root README's Demo
Mode section) and returned as framework-free `ParsedEvent`s, same as a real
parser -- the caller turns them into `SecurityEvent` rows.
"""

from datetime import datetime, timedelta

from parsers.base import ParsedEvent

SCAN_PATHS = [
    "/admin", "/wp-login.php", "/.env", "/config.php", "/backup.zip",
    "/.git/config", "/phpmyadmin", "/api/v1/users", "/server-status",
    "/.aws/credentials", "/xmlrpc.php", "/db.sql",
]


def brute_force_scenario(*, source_ip: str, username: str, start_time: datetime) -> list[ParsedEvent]:
    """5+ failed logins from one IP within 5 minutes -> AUTH-BRUTE-001."""
    events: list[ParsedEvent] = []
    ts = start_time
    for i in range(7):
        port = 40000 + i
        events.append(
            ParsedEvent(
                timestamp=ts,
                event_type="AUTHENTICATION_FAILURE",
                source="linux-auth",
                result="FAILURE",
                severity="LOW",
                source_ip=source_ip,
                source_port=port,
                username=username,
                action="ssh_login",
                message=f"Failed password for {username}",
                raw_log=f"Failed password for {username} from {source_ip} port {port} ssh2",
                metadata={"protocol": "ssh", "scenario": "brute_force"},
            )
        )
        ts += timedelta(seconds=40)
    return events


def account_compromise_scenario(*, source_ip: str, username: str, start_time: datetime) -> list[ParsedEvent]:
    """5+ failures then a success (AUTH-COMP-002), then an admin action that's
    also this account's first-ever privileged activity (PRIV-ESC-005)."""
    events: list[ParsedEvent] = []
    ts = start_time
    for i in range(6):
        port = 41000 + i
        events.append(
            ParsedEvent(
                timestamp=ts,
                event_type="AUTHENTICATION_FAILURE",
                source="linux-auth",
                result="FAILURE",
                severity="LOW",
                source_ip=source_ip,
                source_port=port,
                username=username,
                action="ssh_login",
                message=f"Failed password for {username}",
                raw_log=f"Failed password for {username} from {source_ip} port {port} ssh2",
                metadata={"protocol": "ssh", "scenario": "account_compromise"},
            )
        )
        ts += timedelta(seconds=45)

    events.append(
        ParsedEvent(
            timestamp=ts,
            event_type="AUTHENTICATION_SUCCESS",
            source="linux-auth",
            result="SUCCESS",
            severity="INFORMATIONAL",
            source_ip=source_ip,
            username=username,
            action="ssh_login",
            message=f"Accepted password for {username}",
            raw_log=f"Accepted password for {username} from {source_ip} port 41999 ssh2",
            metadata={"protocol": "ssh", "scenario": "account_compromise"},
        )
    )
    ts += timedelta(seconds=30)

    events.append(
        ParsedEvent(
            timestamp=ts,
            event_type="ADMIN_ACTION",
            source="application-server",
            result="SUCCESS",
            severity="HIGH",
            source_ip=source_ip,
            username=username,
            action="grant_admin_role",
            message=f"{username} granted an administrator role to a new account",
            raw_log=f"{ts.isoformat()} WARN {username} performed admin action: grant_role(new_account)",
            metadata={"scenario": "account_compromise"},
        )
    )
    return events


def multi_account_scenario(*, source_ip: str, usernames: list[str], start_time: datetime) -> list[ParsedEvent]:
    """One IP attempting authentication against many distinct usernames ->
    AUTH-MULTI-003."""
    events: list[ParsedEvent] = []
    ts = start_time
    for i, username in enumerate(usernames):
        port = 42000 + i
        events.append(
            ParsedEvent(
                timestamp=ts,
                event_type="AUTHENTICATION_FAILURE",
                source="linux-auth",
                result="FAILURE",
                severity="LOW",
                source_ip=source_ip,
                source_port=port,
                username=username,
                action="ssh_login",
                message=f"Failed password for {username}",
                raw_log=f"Failed password for {username} from {source_ip} port {port} ssh2",
                metadata={"protocol": "ssh", "scenario": "multi_account"},
            )
        )
        ts += timedelta(seconds=20)
    return events


def web_scanning_scenario(*, source_ip: str, start_time: datetime) -> list[ParsedEvent]:
    """Repeated 403/404 responses across many distinct paths from one IP ->
    WEB-SCAN-004. Detection only -- no exploitation is attempted or simulated."""
    events: list[ParsedEvent] = []
    ts = start_time
    for i, path in enumerate(SCAN_PATHS):
        status = 403 if i % 3 == 0 else 404
        events.append(
            ParsedEvent(
                timestamp=ts,
                event_type="WEB_REQUEST",
                source="web-server",
                result="FAILURE",
                severity="MEDIUM" if status == 403 else "LOW",
                source_ip=source_ip,
                action="GET",
                message=f"GET {path} -> {status}",
                raw_log=f'{source_ip} - - [{ts.strftime("%d/%b/%Y:%H:%M:%S %z")}] "GET {path} HTTP/1.1" {status} 0',
                metadata={"path": path, "status": status, "scenario": "web_scanning"},
            )
        )
        ts += timedelta(seconds=5)
    return events


SCENARIOS = {
    "brute_force": {
        "title": "Brute Force",
        "description": "Repeated failed SSH logins against one account from a single IP.",
        "rule_id": "AUTH-BRUTE-001",
    },
    "account_compromise": {
        "title": "Account Compromise",
        "description": "Failed logins followed by success, then a first-time admin action.",
        "rule_id": "AUTH-COMP-002",
    },
    "multi_account": {
        "title": "Multi-Account Attack",
        "description": "One IP attempting to authenticate as many different users.",
        "rule_id": "AUTH-MULTI-003",
    },
    "web_scanning": {
        "title": "Web Scanning",
        "description": "Repeated 403/404 responses across many paths from one IP.",
        "rule_id": "WEB-SCAN-004",
    },
}
