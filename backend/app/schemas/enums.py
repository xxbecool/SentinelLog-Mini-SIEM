from enum import StrEnum


class EventResult(StrEnum):
    SUCCESS = "SUCCESS"
    FAILURE = "FAILURE"
    UNKNOWN = "UNKNOWN"


class Severity(StrEnum):
    """Ordered low -> high. Severity is always assigned by detection logic, never
    randomly -- see docs/detection-rules.md for the reasoning behind each rule."""

    INFORMATIONAL = "INFORMATIONAL"
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class EventType(StrEnum):
    AUTHENTICATION_SUCCESS = "AUTHENTICATION_SUCCESS"
    AUTHENTICATION_FAILURE = "AUTHENTICATION_FAILURE"
    LOGOUT = "LOGOUT"
    WEB_REQUEST = "WEB_REQUEST"
    DNS_REQUEST = "DNS_REQUEST"
    ADMIN_ACTION = "ADMIN_ACTION"
    FIREWALL_BLOCK = "FIREWALL_BLOCK"
    APPLICATION_EVENT = "APPLICATION_EVENT"
    OTHER = "OTHER"


class IncidentStatus(StrEnum):
    OPEN = "OPEN"
    INVESTIGATING = "INVESTIGATING"
    CONTAINED = "CONTAINED"
    RESOLVED = "RESOLVED"
    FALSE_POSITIVE = "FALSE_POSITIVE"
