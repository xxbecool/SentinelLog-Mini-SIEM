from fastapi import Header, HTTPException, status

from app.config import get_settings


def require_api_key(x_api_key: str | None = Header(default=None, alias="X-API-Key")) -> None:
    """Guards log ingestion: a real log shipper needs a key, but the public
    read-only demo (and the analyst-facing incident/scenario actions used from
    the UI) stays open, matching this project's "no login" browsing model."""
    settings = get_settings()
    if x_api_key != settings.api_secret:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or missing API key")
