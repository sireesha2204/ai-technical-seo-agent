"""Verify PostgreSQL transaction integrity and isolation."""

from uuid import uuid4

import pytest
from sqlalchemy import select
from sqlalchemy.engine import Connection, Engine
from sqlalchemy.exc import IntegrityError
from test_project_scope import (
    Scope,
    create_scope,
    execution_insert,
    goal_insert,
)

from app.models.execution import AgentExecution, AgentGoal
from app.models.project import Project
from app.models.user import User
from app.models.website import Website

pytestmark = pytest.mark.integration

users = User.__table__
projects = Project.__table__
websites = Website.__table__
goals = AgentGoal.__table__
executions = AgentExecution.__table__


def assert_scope_absent(
    connection: Connection,
    scope: Scope,
) -> None:
    records = (
        (users, scope.user_id),
        (projects, scope.project_id),
        (websites, scope.website_id),
        (goals, scope.goal_id),
    )

    for relation, record_id in records:
        result = connection.execute(
            select(relation.c.id).where(relation.c.id == record_id)
        ).scalar_one_or_none()

        assert result is None


def test_multi_table_rollback(
    pg_engine: Engine,
) -> None:
    execution_id = uuid4()

    with pg_engine.connect() as connection:
        transaction = connection.begin()

        try:
            scope = create_scope(connection)

            connection.execute(
                execution_insert(
                    scope,
                    scope.goal_id,
                    execution_id,
                )
            )

            assert (
                connection.execute(
                    select(executions.c.id).where(executions.c.id == execution_id)
                ).scalar_one()
                == execution_id
            )

        finally:
            transaction.rollback()

    with pg_engine.connect() as connection:
        assert_scope_absent(connection, scope)

        result = connection.execute(
            select(executions.c.id).where(executions.c.id == execution_id)
        ).scalar_one_or_none()

        assert result is None


def test_failed_transaction_rolls_back_all_writes(
    pg_engine: Engine,
) -> None:
    with pg_engine.connect() as connection:
        transaction = connection.begin()

        try:
            scope = create_scope(connection)

            with pytest.raises(IntegrityError) as error:
                connection.execute(
                    goal_insert(
                        scope,
                        uuid4(),
                        uuid4(),
                    )
                )

            assert error.value.orig.sqlstate == "23503"

        finally:
            transaction.rollback()

    with pg_engine.connect() as connection:
        assert_scope_absent(connection, scope)


def test_savepoint_preserves_outer_transaction(
    db_connection: Connection,
) -> None:
    outer_scope = create_scope(db_connection)

    with pytest.raises(IntegrityError) as error, db_connection.begin_nested():
        inner_scope = create_scope(db_connection)

        db_connection.execute(
            goal_insert(
                inner_scope,
                uuid4(),
                uuid4(),
            )
        )

    assert error.value.orig.sqlstate == "23503"

    assert_scope_absent(db_connection, inner_scope)

    outer_project = db_connection.execute(
        select(projects.c.id).where(projects.c.id == outer_scope.project_id)
    ).scalar_one()

    assert outer_project == outer_scope.project_id


def test_uncommitted_records_not_visible(
    pg_engine: Engine,
) -> None:
    with pg_engine.connect() as writer:
        transaction = writer.begin()

        try:
            scope = create_scope(writer)

            with pg_engine.connect() as reader:
                assert_scope_absent(reader, scope)

        finally:
            transaction.rollback()

    with pg_engine.connect() as reader:
        assert_scope_absent(reader, scope)
