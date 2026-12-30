from fastapi import APIRouter

from app.core.config import get_settings

router = APIRouter(prefix="/health", tags=["System Health"])


@router.get("/live")
async def liveness() -> dict[str, str]:
    return {
        "status": "alive",
        "service": "api",
    }


@router.get("/ready")
async def readiness() -> dict[str, str]:
    settings = get_settings()

    return {
        "status": "ready",
        "scope": "api_foundation",
        "configuration": "valid",
        "execution_mode": settings.agent_execution_mode,
        "database": "not_configured",
        "ai_provider": "not_configured",
        "seo_engine": "not_implemented",
    }
