from functools import lru_cache

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine, make_url

from app.core.config import get_settings


class DatabaseConfigurationError(RuntimeError):
    """Raised when database configuration is invalid."""


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    settings = get_settings()
    database_url = settings.database_url.get_secret_value()

    if not database_url:
        raise DatabaseConfigurationError("Database URL is not configured.")

    try:
        url = make_url(database_url)
    except Exception:
        raise DatabaseConfigurationError("Invalid database URL.") from None

    if url.drivername != "postgresql+psycopg":
        raise DatabaseConfigurationError("Only PostgreSQL with Psycopg is supported.")

    return create_engine(
        url,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=2,
        pool_timeout=10,
        pool_recycle=1800,
        connect_args={"connect_timeout": 5},
        echo=False,
        hide_parameters=True,
    )
