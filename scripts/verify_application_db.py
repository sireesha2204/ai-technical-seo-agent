"""Verify live development database access through application services."""

import sys
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import SQLAlchemyError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.config import get_settings  # noqa: E402
from app.infrastructure.database.engine import get_engine  # noqa: E402
from app.infrastructure.database.session import session_scope  # noqa: E402


def main() -> None:
    settings = get_settings()
    url = make_url(settings.database_url.get_secret_value())

    expected = (
        "postgresql+psycopg",
        "127.0.0.1",
        5432,
        "seo_agent_dev",
        "seo_agent_app",
    )

    actual = (
        url.drivername,
        url.host,
        url.port,
        url.database,
        url.username,
    )

    if actual != expected:
        raise SystemExit("Unexpected database configuration.")

    engine = get_engine()

    try:
        with session_scope() as session:
            session.execute(text("SET TRANSACTION READ ONLY"))

            identity = session.execute(
                text("SELECT current_database(), current_user, current_schema()")
            ).one()

            if tuple(identity) != (
                "seo_agent_dev",
                "seo_agent_app",
                "public",
            ):
                raise RuntimeError("Database identity mismatch.")

            result = session.execute(text("SELECT 1")).scalar_one()

            projects = session.execute(text("SELECT COUNT(*) FROM public.projects")).scalar_one()

            tables = session.execute(
                text(
                    "SELECT COUNT(*) FROM pg_tables "
                    "WHERE schemaname = 'public' "
                    "AND tablename <> 'alembic_version'"
                )
            ).scalar_one()

            if result != 1 or tables != 29:
                raise RuntimeError("Unexpected database verification result.")

            print("=" * 50)
            print("APPLICATION DATABASE VERIFICATION")
            print("=" * 50)
            print("Database:", identity[0])
            print("Application role:", identity[1])
            print("Schema:", identity[2])
            print("Database engine: Connected")
            print("Session lifecycle: Active")
            print("Application table access: Verified")
            print("Application tables:", tables)
            print("Existing projects:", projects)

        print("Session lifecycle: Completed successfully")
        print("APPLICATION DATABASE VERIFICATION PASSED")

    except SQLAlchemyError:
        raise SystemExit("Application database verification failed.") from None

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
