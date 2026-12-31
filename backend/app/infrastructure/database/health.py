"""Database readiness checks."""

from enum import StrEnum

from sqlalchemy.exc import SQLAlchemyError

from app.core.config import get_settings
from app.infrastructure.database.engine import (
    DatabaseConfigurationError,
    get_engine,
)


class DatabaseReadiness(StrEnum):
    AVAILABLE = "available"
    NOT_CONFIGURED = "not_configured"
    UNAVAILABLE = "unavailable"


def check_database_readiness() -> DatabaseReadiness:
    settings = get_settings()

    if not settings.database_url.get_secret_value():
        return DatabaseReadiness.NOT_CONFIGURED

    try:
        engine = get_engine()

        with engine.connect() as connection:
            result = connection.exec_driver_sql("SELECT 1").scalar_one()

            if result != 1:
                return DatabaseReadiness.UNAVAILABLE

            connection.exec_driver_sql("SELECT 1 FROM public.projects LIMIT 1")

        return DatabaseReadiness.AVAILABLE

    except (SQLAlchemyError, DatabaseConfigurationError):
        return DatabaseReadiness.UNAVAILABLE
