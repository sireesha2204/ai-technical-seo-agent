"""Verify the migrated test database against application metadata."""

import sys
from getpass import getpass
from pathlib import Path

from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import create_engine, inspect
from sqlalchemy.engine import URL

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

import app.models  # noqa: E402, F401
from app.infrastructure.database.base import Base  # noqa: E402


def main() -> None:
    if len(sys.argv) > 2:
        raise SystemExit("Provide only one database name.")

    database = sys.argv[1] if len(sys.argv) == 2 else "seo_agent_test"

    if database not in {"seo_agent_test", "seo_agent_dev"}:
        raise SystemExit("Unauthorized database.")

    password = getpass("Enter migration user password: ")

    if not password:
        raise SystemExit("Password cannot be empty.")

    url = URL.create(
        drivername="postgresql+psycopg",
        username="seo_agent_migrator",
        password=password,
        host="127.0.0.1",
        port=5432,
        database=database,
    )

    engine = create_engine(
        url,
        connect_args={"connect_timeout": 5},
        hide_parameters=True,
    )

    try:
        with engine.connect() as connection:
            connection.exec_driver_sql("SET TRANSACTION READ ONLY")

            identity = connection.exec_driver_sql(
                "SELECT current_database(), current_user, current_schema()"
            ).one()

            if tuple(identity) != (
                database,
                "seo_agent_migrator",
                "public",
            ):
                raise RuntimeError("Database identity mismatch.")

            versions = (
                connection.exec_driver_sql("SELECT version_num FROM public.alembic_version")
                .scalars()
                .all()
            )

            if versions != ["6b2f4d9a01ce"]:
                raise RuntimeError("Unexpected migration revision.")

            inspector = inspect(connection)

            expected = set(Base.metadata.tables)
            actual = set(inspector.get_table_names(schema="public"))
            actual.discard("alembic_version")

            missing = expected - actual
            unexpected = actual - expected

            migration_context = MigrationContext.configure(
                connection,
                opts={"compare_type": True},
            )

            differences = compare_metadata(
                migration_context,
                Base.metadata,
            )

            constraint_errors = []

            for name, table in Base.metadata.tables.items():
                if name not in actual:
                    continue

                expected_checks = {
                    item.name
                    for item in table.constraints
                    if item.__class__.__name__ == "CheckConstraint"
                }

                actual_checks = {
                    item["name"]
                    for item in inspector.get_check_constraints(
                        name,
                        schema="public",
                    )
                }

                if expected_checks != actual_checks:
                    constraint_errors.append(name)

            print("=" * 50)
            print("DATABASE SCHEMA VERIFICATION")
            print("=" * 50)
            print("Database:", identity[0])
            print("Migration revision:", versions[0])
            print("Expected tables:", len(expected))
            print("Actual tables:", len(actual))
            print("Missing tables:", sorted(missing))
            print("Unexpected tables:", sorted(unexpected))
            print("Schema differences:", len(differences))
            print("Check constraint mismatches:", constraint_errors)

            for difference in differences:
                print(difference)

            if missing or unexpected or differences or constraint_errors:
                raise SystemExit("SCHEMA VERIFICATION FAILED")

            print("SCHEMA VERIFICATION PASSED")

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
