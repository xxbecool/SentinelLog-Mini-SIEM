"""Parser for a simple synthetic firewall log format:

2026-01-12T10:32:15Z BLOCK TCP 203.0.113.5:4444 -> 10.0.0.10:22
"""

import re
from datetime import datetime, timezone

from parsers.base import LogParser, ParsedEvent

_FIREWALL_LINE = re.compile(
    r"^(?P<time>\S+)\s+(?P<action>BLOCK|ALLOW)\s+(?P<protocol>\S+)\s+"
    r"(?P<src_ip>[\d.]+):(?P<src_port>\d+)\s*->\s*(?P<dst_ip>[\d.]+):(?P<dst_port>\d+)"
)


class FirewallParser(LogParser):
    source_name = "firewall"

    def parse(self, line: str, *, timestamp: datetime | None = None) -> ParsedEvent | None:
        line = line.strip()
        if not line:
            return None

        match = _FIREWALL_LINE.match(line)
        if not match:
            return None

        ts = timestamp
        if ts is None:
            try:
                ts = datetime.fromisoformat(match.group("time").replace("Z", "+00:00"))
            except ValueError:
                ts = datetime.now(timezone.utc)

        is_block = match.group("action") == "BLOCK"

        return ParsedEvent(
            timestamp=ts,
            event_type="FIREWALL_BLOCK" if is_block else "OTHER",
            source=self.source_name,
            result="FAILURE" if is_block else "SUCCESS",
            severity="LOW" if is_block else "INFORMATIONAL",
            source_ip=match.group("src_ip"),
            destination_ip=match.group("dst_ip"),
            source_port=int(match.group("src_port")),
            destination_port=int(match.group("dst_port")),
            action=match.group("action"),
            message=line,
            raw_log=line,
            metadata={"protocol": match.group("protocol")},
        )
