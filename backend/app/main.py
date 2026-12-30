from fastapi import FastAPI

from app.api.error_handlers import register_exception_handlers
from app.api.middleware import register_middleware
from app.api.v1.router import api_router
from app.core.config import get_settings
from app.observability.logging_config import configure_logging


def create_app() -> FastAPI:
    settings = get_settings()

    configure_logging(settings.log_level)

    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="AI-Powered Autonomous Technical SEO Engineer",
        debug=settings.app_debug,
    )

    application.include_router(api_router)

    register_exception_handlers(application)
    register_middleware(application)

    @application.get("/", tags=["System"])
    async def root() -> dict[str, str]:
        return {
            "application": settings.app_name,
            "version": settings.app_version,
            "status": "running",
            "environment": settings.app_env,
            "execution_mode": settings.agent_execution_mode,
        }

    return application


app = create_app()
