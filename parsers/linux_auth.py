"""Parser for Linux/OpenSSH authentication log lines (the sshd lines you'd
find in /var/log/auth.log or journalctl -u ssh).

Supports:
  - Failed password for <user> from <ip> port <port> ssh2
  - Failed password for invalid user <user> from <ip> port <port> ssh2
  - Accepted password for <user> from <ip> port <port> ssh2
  - Invalid user <user> from <ip>

Lines may optionally carry a standard syslog prefix
("Mon DD HH:MM:SS host sshd[pid]: <message>"); when present, the timestamp is
parsed from it (assuming the current year, since syslog omits it).
"""

import re
from datetime import datetime, timezone

from parsers.base import LogParser, ParsedEvent

_SYSLOG_PREFIX = re.compile(
    r"^(?P<month>\w{3})\s+(?P<day>\d{1,2})\s+(?P<time>\d{2}:\d{2}:\d{2})\s+\S+\s+sshd\[\d+\]:\s*(?P<msg>.+)$"
)
_FAILED_PASSWORD = re.compile(
    r"^Failed password for (?P<invalid>invalid user )?(?P<user>\S+) from (?P<ip>\S+) port (?P<port>\d+)"
)
_ACCEPTED_PASSWORD = re.compile(r"^Accepted password for (?P<user>\S+) from (?P<ip>\S+) port (?P<port>\d+)")
_INVALID_USER = re.compile(r"^Invalid user (?P<user>\S+) from (?P<ip>\S+)")

_MONTHS = {
    "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
    "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12,
}


class LinuxAuthParser(LogParser):
    source_name = "linux-auth"

    def parse(self, line: str, *, timestamp: datetime | None = None) -> ParsedEvent | None:
        line = line.strip()
        if not line:
            return None

        message = line
        ts = timestamp

        if prefix_match := _SYSLOG_PREFIX.match(line):
            message = prefix_match.group("msg")
            if ts is None:
                ts = _parse_syslog_timestamp(
                    prefix_match.group("month"), prefix_match.group("day"), prefix_match.group("time")
                )

        if ts is None:
            ts = datetime.now(timezone.utc)

        if match := _FAILED_PASSWORD.match(message):
            is_invalid_user = bool(match.group("invalid"))
            return ParsedEvent(
                timestamp=ts,
                event_type="AUTHENTICATION_FAILURE",
                source=self.source_name,
                result="FAILURE",
                severity="LOW",
                source_ip=match.group("ip"),
                source_port=int(match.group("port")),
                username=match.group("user"),
                action="ssh_login",
                message=message,
                raw_log=line,
                metadata={"invalid_user": is_invalid_user, "protocol": "ssh"},
            )

        if match := _ACCEPTED_PASSWORD.match(message):
            return ParsedEvent(
                timestamp=ts,
                event_type="AUTHENTICATION_SUCCESS",
                source=self.source_name,
                result="SUCCESS",
                severity="INFORMATIONAL",
                source_ip=match.group("ip"),
                source_port=int(match.group("port")),
                username=match.group("user"),
                action="ssh_login",
                message=message,
                raw_log=line,
                metadata={"protocol": "ssh"},
            )

        if match := _INVALID_USER.match(message):
            return ParsedEvent(
                timestamp=ts,
                event_type="AUTHENTICATION_FAILURE",
                source=self.source_name,
                result="FAILURE",
                severity="LOW",
                source_ip=match.group("ip"),
                username=match.group("user"),
                action="ssh_login",
                message=message,
                raw_log=line,
                metadata={"invalid_user": True, "protocol": "ssh"},
            )

        return None


def _parse_syslog_timestamp(month: str, day: str, time_str: str) -> datetime:
    year = datetime.now(timezone.utc).year
    hour, minute, second = (int(part) for part in time_str.split(":"))
    return datetime(year, _MONTHS[month], int(day), hour, minute, second, tzinfo=timezone.utc)
