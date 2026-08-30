"""Correlation rules: decide whether a detection finding's evidence is rich
enough to become an Incident (an analyst case), not just an Alert.
"""

MIN_EVENTS_FOR_INCIDENT = 2


def should_create_incident(event_count: int) -> bool:
    """A finding backed by 2+ related events tells a story worth an analyst's
    attention as its own case, not just a single-row alert. A one-off finding
    (e.g. a lone privileged action) still becomes an Alert either way."""
    return event_count >= MIN_EVENTS_FOR_INCIDENT
