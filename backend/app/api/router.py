from fastapi import APIRouter

from app.api import (
    alerts,
    dashboard,
    demo,
    detection_rules,
    events,
    health,
    incidents,
    ip,
    log_sources,
    logs,
    search,
    users,
)

api_router = APIRouter(prefix="/api")
api_router.include_router(health.router)
api_router.include_router(events.router)
api_router.include_router(logs.router)
api_router.include_router(alerts.router)
api_router.include_router(incidents.router)
api_router.include_router(detection_rules.router)
api_router.include_router(ip.router)
api_router.include_router(users.router)
api_router.include_router(dashboard.router)
api_router.include_router(log_sources.router)
api_router.include_router(search.router)
api_router.include_router(demo.router)
