"""Verify live PostgreSQL connectivity and role permissions."""

import pytest
from sqlalchemy.engine import Connection

pytestmark = pytest.mark.integration


def test_database_connection(
    db_connection: Connection,
) -> None:
    result = db_connection.exec_driver_sql("SELECT 1").scalar_one()

    assert result == 1


def test_database_identity(
    db_connection: Connection,
) -> None:
    result = db_connection.exec_driver_sql("SELECT current_database(), current_user").one()

    assert tuple(result) == (
        "seo_agent_test",
        "seo_agent_test_app",
    )


def test_no_schema_creation_permission(
    db_connection: Connection,
) -> None:
    result = db_connection.exec_driver_sql(
        "SELECT has_schema_privilege(current_user, 'public', 'CREATE')"
    ).scalar_one()

    assert result is False


def test_no_development_database_access(
    db_connection: Connection,
) -> None:
    result = db_connection.exec_driver_sql(
        "SELECT has_database_privilege(current_user, 'seo_agent_dev', 'CONNECT')"
    ).scalar_one()

    assert result is False


def test_audit_permissions(
    db_connection: Connection,
) -> None:
    result = db_connection.exec_driver_sql(
        """
        SELECT
            has_table_privilege(
                current_user, 'public.audit_events', 'SELECT'
            ),
            has_table_privilege(
                current_user, 'public.audit_events', 'INSERT'
            ),
            has_table_privilege(
                current_user, 'public.audit_events', 'UPDATE'
            ),
            has_table_privilege(
                current_user, 'public.audit_events', 'DELETE'
            )
        """
    ).one()

    assert tuple(result) == (True, True, False, False)


def test_migration_table_protection(
    db_connection: Connection,
) -> None:
    result = db_connection.exec_driver_sql(
        """
        SELECT
            has_table_privilege(
                current_user, 'public.alembic_version', 'SELECT'
            ),
            has_table_privilege(
                current_user, 'public.alembic_version', 'UPDATE'
            )
        """
    ).one()

    assert tuple(result) == (False, False)
