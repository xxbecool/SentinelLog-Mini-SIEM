import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.router import api_router
from app.config import get_settings
from app.database import SessionLocal
from app.middleware import RateLimitMiddleware, SecurityHeadersMiddleware
from app.services.detection_rules_sync import sync_detection_rules

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("sentinellog")

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    db = SessionLocal()
    try:
        sync_detection_rules(db)
    except Exception:
        # A database that isn't reachable/migrated yet shouldn't crash app
        # startup -- the catalog just stays empty until it is.
        logger.exception("Could not sync detection rule catalog on startup")
    finally:
        db.close()
    yield


app = FastAPI(
    title="SentinelLog API",
    description=(
        "Security Log Analyzer & Mini SIEM. "
        "Handles log ingestion, normalization, detection and investigation of security events."
    ),
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled exception on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


app.include_router(api_router)


@app.get("/")
def root() -> dict[str, str]:
    return {"service": "sentinellog-api", "docs": "/docs"}
