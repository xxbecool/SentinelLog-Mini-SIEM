from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.log_source import LogSource
from app.schemas.log_source import LogSourceRead

router = APIRouter(prefix="/log-sources", tags=["log-sources"])


@router.get("", response_model=list[LogSourceRead])
def list_log_sources(db: Annotated[Session, Depends(get_db)]) -> list[LogSourceRead]:
    sources = db.scalars(select(LogSource).order_by(LogSource.name)).all()
    return [LogSourceRead.from_model(source) for source in sources]
