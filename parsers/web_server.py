"""Parser for web server access logs in the Combined Log Format, e.g.:

192.168.1.10 - - [12/Jan/2026:10:32:15 +0000] "GET /admin HTTP/1.1" 403 512 "-" "curl/7.68.0"
"""

import re
from datetime import datetime, timezone

from parsers.base import LogParser, ParsedEvent

_COMBINED_LOG = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] '
    r'"(?P<method>[A-Z]+) (?P<path>\S+)[^"]*" (?P<status>\d{3}) (?P<size>\S+)'
)


class WebServerParser(LogParser):
    source_name = "web-server"

    def parse(self, line: str, *, timestamp: datetime | None = None) -> ParsedEvent | None:
        line = line.strip()
        if not line:
            return None

        match = _COMBINED_LOG.match(line)
        if not match:
            return None

        status = int(match.group("status"))
        ts = timestamp
        if ts is None:
            ts = _parse_apache_time(match.group("time"))

        if status >= 500:
            severity = "MEDIUM"
        elif status in (401, 403):
            severity = "MEDIUM"
        elif status == 404:
            severity = "LOW"
        else:
            severity = "INFORMATIONAL"

        return ParsedEvent(
            timestamp=ts,
            event_type="WEB_REQUEST",
            source=self.source_name,
            result="SUCCESS" if status < 400 else "FAILURE",
            severity=severity,
            source_ip=match.group("ip"),
            action=match.group("method"),
            message=f"{match.group('method')} {match.group('path')} -> {status}",
            raw_log=line,
            metadata={"path": match.group("path"), "status": status, "response_size": match.group("size")},
        )


def _parse_apache_time(raw: str) -> datetime:
    try:
        return datetime.strptime(raw, "%d/%b/%Y:%H:%M:%S %z")
    except ValueError:
        return datetime.now(timezone.utc)
