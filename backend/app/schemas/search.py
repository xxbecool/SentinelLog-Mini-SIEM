from pydantic import BaseModel

from app.schemas.alert import AlertRead
from app.schemas.event import SecurityEventRead
from app.schemas.incident import IncidentRead


class SearchResults(BaseModel):
    query: str
    events: list[SecurityEventRead]
    alerts: list[AlertRead]
    incidents: list[IncidentRead]
