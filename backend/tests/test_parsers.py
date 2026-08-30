from parsers.firewall import FirewallParser
from parsers.linux_auth import LinuxAuthParser
from parsers.web_server import WebServerParser


class TestLinuxAuthParser:
    parser = LinuxAuthParser()

    def test_failed_password(self):
        event = self.parser.parse("Failed password for admin from 192.168.1.50 port 51515 ssh2")
        assert event is not None
        assert event.event_type == "AUTHENTICATION_FAILURE"
        assert event.result == "FAILURE"
        assert event.username == "admin"
        assert event.source_ip == "192.168.1.50"
        assert event.metadata["invalid_user"] is False

    def test_failed_password_invalid_user(self):
        event = self.parser.parse("Failed password for invalid user ghost from 10.0.0.5 port 4444 ssh2")
        assert event is not None
        assert event.event_type == "AUTHENTICATION_FAILURE"
        assert event.username == "ghost"
        assert event.metadata["invalid_user"] is True

    def test_accepted_password(self):
        event = self.parser.parse("Accepted password for alice from 10.20.1.5 port 33221 ssh2")
        assert event is not None
        assert event.event_type == "AUTHENTICATION_SUCCESS"
        assert event.result == "SUCCESS"
        assert event.username == "alice"

    def test_invalid_user(self):
        event = self.parser.parse("Invalid user backdoor from 203.0.113.9")
        assert event is not None
        assert event.event_type == "AUTHENTICATION_FAILURE"
        assert event.username == "backdoor"
        assert event.metadata["invalid_user"] is True

    def test_syslog_prefix_is_stripped_and_parsed(self):
        event = self.parser.parse("Jan 12 10:32:15 host sshd[1234]: Accepted password for bob from 10.0.0.1 port 22 ssh2")
        assert event is not None
        assert event.username == "bob"
        assert event.timestamp.month == 1
        assert event.timestamp.day == 12

    def test_malformed_line_returns_none(self):
        assert self.parser.parse("this is not an auth log line at all") is None

    def test_empty_line_returns_none(self):
        assert self.parser.parse("   ") is None


class TestWebServerParser:
    parser = WebServerParser()

    def test_successful_request(self):
        line = '192.168.1.10 - - [12/Jan/2026:10:32:15 +0000] "GET /dashboard HTTP/1.1" 200 512'
        event = self.parser.parse(line)
        assert event is not None
        assert event.event_type == "WEB_REQUEST"
        assert event.result == "SUCCESS"
        assert event.metadata["status"] == 200

    def test_forbidden_request(self):
        line = '203.0.113.5 - - [12/Jan/2026:10:32:15 +0000] "GET /admin HTTP/1.1" 403 128'
        event = self.parser.parse(line)
        assert event is not None
        assert event.result == "FAILURE"
        assert event.metadata["status"] == 403
        assert event.severity == "MEDIUM"

    def test_malformed_line_returns_none(self):
        assert self.parser.parse("not a web log line") is None


class TestFirewallParser:
    parser = FirewallParser()

    def test_block(self):
        line = "2026-01-12T10:32:15Z BLOCK TCP 203.0.113.5:4444 -> 10.0.0.10:22"
        event = self.parser.parse(line)
        assert event is not None
        assert event.event_type == "FIREWALL_BLOCK"
        assert event.result == "FAILURE"
        assert event.source_ip == "203.0.113.5"
        assert event.destination_port == 22

    def test_allow(self):
        line = "2026-01-12T10:32:15Z ALLOW TCP 10.0.0.5:5000 -> 10.0.0.10:443"
        event = self.parser.parse(line)
        assert event is not None
        assert event.event_type == "OTHER"
        assert event.result == "SUCCESS"

    def test_malformed_line_returns_none(self):
        assert self.parser.parse("garbage firewall line") is None
