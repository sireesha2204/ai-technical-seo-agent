from fastapi import APIRouter, Response, status

from app.core.config import get_settings
from app.infrastructure.database.health import (
    DatabaseReadiness,
    check_database_readiness,
)

router = APIRouter(prefix="/health", tags=["System Health"])


@router.get("/live")
async def liveness() -> dict[str, str]:
    return {
        "status": "alive",
        "service": "api",
    }


@router.get(
    "/ready",
    responses={503: {"description": "Database is not ready"}},
)
def readiness(response: Response) -> dict[str, str]:
    settings = get_settings()
    database = check_database_readiness()

    ready = database == DatabaseReadiness.AVAILABLE

    if not ready:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return {
        "status": "ready" if ready else "not_ready",
        "scope": "api_foundation",
        "configuration": "valid",
        "execution_mode": settings.agent_execution_mode,
        "database": database.value,
        "ai_provider": "not_configured",
        "seo_engine": "not_implemented",
    }
