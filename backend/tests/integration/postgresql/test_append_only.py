"""Verify append-only database permission enforcement."""

import pytest
from sqlalchemy import column, false, table
from sqlalchemy.engine import Connection
from sqlalchemy.exc import DBAPIError

pytestmark = pytest.mark.integration

APPEND_ONLY_TABLES = (
    "audit_events",
    "evidence_records",
    "workflow_transitions",
    "execution_checkpoints",
    "execution_events",
    "link_observations",
    "finding_evidence",
    "performance_measurements",
    "website_configurations",
)


@pytest.mark.parametrize("table_name", APPEND_ONLY_TABLES)
@pytest.mark.parametrize("operation", ["update", "delete"])
def test_append_only_modification_rejected(
    db_connection: Connection,
    table_name: str,
    operation: str,
) -> None:
    relation = table(
        table_name,
        column("project_id"),
        schema="public",
    )

    if operation == "update":
        statement = relation.update().where(false()).values(project_id=relation.c.project_id)
    else:
        statement = relation.delete().where(false())

    with pytest.raises(DBAPIError) as error, db_connection.begin_nested():
        db_connection.execute(statement)

    assert error.value.orig.sqlstate == "42501"


@pytest.mark.parametrize("table_name", APPEND_ONLY_TABLES)
def test_append_only_permissions(
    db_connection: Connection,
    table_name: str,
) -> None:
    qualified_name = f"public.{table_name}"

    result = db_connection.exec_driver_sql(
        """
        SELECT
            has_table_privilege(current_user, %s, 'SELECT'),
            has_table_privilege(current_user, %s, 'INSERT'),
            has_table_privilege(current_user, %s, 'UPDATE'),
            has_table_privilege(current_user, %s, 'DELETE')
        """,
        (qualified_name,) * 4,
    ).one()

    assert tuple(result) == (True, True, False, False)
