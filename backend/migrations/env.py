import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool
from sqlalchemy.engine import make_url

import app.models  # noqa: F401
from app.infrastructure.database.base import Base

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def get_migration_url():
    raw_url = os.environ.get("MIGRATION_DATABASE_URL", "")

    if not raw_url:
        raise RuntimeError("Migration database URL is missing.")

    try:
        url = make_url(raw_url)
    except Exception:
        raise RuntimeError("Invalid migration URL.") from None

    if url.drivername != "postgresql+psycopg":
        raise RuntimeError("Unsupported database driver.")

    if url.username != "seo_agent_migrator":
        raise RuntimeError("Unauthorized migration user.")

    if url.host != "127.0.0.1" or url.port != 5432:
        raise RuntimeError("Unauthorized database server.")

    if url.database not in {"seo_agent_dev", "seo_agent_test"}:
        raise RuntimeError("Unauthorized database.")

    if url.query:
        raise RuntimeError("Migration URL options are not allowed.")

    return url


def run_migrations_offline():
    context.configure(
        url=get_migration_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    url = get_migration_url()

    engine = create_engine(
        url,
        poolclass=pool.NullPool,
        connect_args={"connect_timeout": 5},
        hide_parameters=True,
        echo=False,
    )

    try:
        with engine.connect() as connection:
            identity = connection.exec_driver_sql("SELECT current_database(), current_user").one()

            if identity[0] != url.database or identity[1] != url.username:
                raise RuntimeError("Database identity mismatch.")

            if config.attributes.get("initial_revision_only"):
                if identity[0] != "seo_agent_test":
                    raise RuntimeError("Initial revision requires the test database.")

                schema = connection.exec_driver_sql("SELECT current_schema()").scalar_one()

                if schema != "public":
                    raise RuntimeError("Unexpected database schema.")

                existing_objects = connection.exec_driver_sql(
                    """
                    SELECT count(*)
                    FROM pg_class c
                    JOIN pg_namespace n ON n.oid = c.relnamespace
                    WHERE n.nspname = 'public'
                    AND c.relkind IN ('r', 'p', 'v', 'm', 'S', 'f')
                    """
                ).scalar_one()

                if existing_objects != 0:
                    raise RuntimeError("Initial migration requires an empty public schema.")

            connection.rollback()

            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                compare_type=True,
            )

            with context.begin_transaction():
                if config.attributes.get("development_initial_upgrade"):
                    if identity[0] != "seo_agent_dev":
                        raise RuntimeError("Development database required.")

                    schema = connection.exec_driver_sql("SELECT current_schema()").scalar_one()

                    if schema != "public":
                        raise RuntimeError("Unexpected schema.")

                    connection.exec_driver_sql("SET LOCAL lock_timeout = '5s'")

                    connection.exec_driver_sql("SELECT pg_advisory_xact_lock(190157)")

                    objects = connection.exec_driver_sql(
                        """
                        SELECT c.relname,
                               c.relkind,
                               pg_get_userbyid(c.relowner)
                        FROM pg_class c
                        JOIN pg_namespace n
                          ON n.oid = c.relnamespace
                        WHERE n.nspname = 'public'
                        AND c.relkind IN
                            ('r', 'p', 'v', 'm', 'S', 'f')
                        """
                    ).all()

                    if objects:
                        allowed = (
                            "alembic_version",
                            "r",
                            "seo_agent_migrator",
                        )

                        if [tuple(row) for row in objects] != [allowed]:
                            raise RuntimeError("Development database is not empty.")

                        connection.exec_driver_sql(
                            "LOCK TABLE public.alembic_version IN ACCESS EXCLUSIVE MODE"
                        )

                        versions = connection.exec_driver_sql(
                            "SELECT COUNT(*) FROM public.alembic_version"
                        ).scalar_one()

                        if versions != 0:
                            raise RuntimeError("Existing development migration detected.")

                if config.attributes.get("project_status_upgrade"):
                    if identity[0] != "seo_agent_test":
                        raise RuntimeError("Test database required.")

                    schema = connection.exec_driver_sql("SELECT current_schema()").scalar_one()

                    if schema != "public":
                        raise RuntimeError("Unexpected schema.")

                    connection.exec_driver_sql("SET LOCAL lock_timeout = '5s'")

                    connection.exec_driver_sql("SELECT pg_advisory_xact_lock(190157)")

                    connection.exec_driver_sql(
                        "LOCK TABLE public.alembic_version IN ACCESS EXCLUSIVE MODE"
                    )

                    versions = (
                        connection.exec_driver_sql("SELECT version_num FROM public.alembic_version")
                        .scalars()
                        .all()
                    )

                    if versions != ["145c8d59e56b"]:
                        raise RuntimeError("Unexpected applied revision.")

                    connection.exec_driver_sql(
                        "LOCK TABLE public.projects IN ACCESS EXCLUSIVE MODE"
                    )

                    invalid = connection.exec_driver_sql(
                        """
                        SELECT COUNT(*)
                        FROM public.projects
                        WHERE status IS NULL
                        OR status NOT IN (
                            'active', 'inactive', 'archived'
                        )
                        """
                    ).scalar_one()

                    if invalid:
                        raise RuntimeError("Invalid project statuses exist.")

                if config.attributes.get("initial_test_upgrade"):
                    if identity[0] != "seo_agent_test":
                        raise RuntimeError("Test database required.")

                    schema = connection.exec_driver_sql("SELECT current_schema()").scalar_one()

                    if schema != "public":
                        raise RuntimeError("Unexpected schema.")

                    connection.exec_driver_sql("SELECT pg_advisory_xact_lock(190157)")

                    objects = connection.exec_driver_sql(
                        """
                        SELECT c.relname,
                               c.relkind,
                               pg_get_userbyid(c.relowner)
                        FROM pg_class c
                        JOIN pg_namespace n
                          ON n.oid = c.relnamespace
                        WHERE n.nspname = 'public'
                        AND c.relkind IN
                            ('r', 'p', 'v', 'm', 'S', 'f')
                        """
                    ).all()

                    if objects:
                        allowed = (
                            "alembic_version",
                            "r",
                            "seo_agent_migrator",
                        )

                        if [tuple(row) for row in objects] != [allowed]:
                            raise RuntimeError("Unexpected database objects.")

                        connection.exec_driver_sql(
                            "LOCK TABLE public.alembic_version IN ACCESS EXCLUSIVE MODE"
                        )

                        versions = connection.exec_driver_sql(
                            "SELECT COUNT(*) FROM public.alembic_version"
                        ).scalar_one()

                        if versions != 0:
                            raise RuntimeError("Migration already applied.")

                context.run_migrations()
    finally:
        engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
