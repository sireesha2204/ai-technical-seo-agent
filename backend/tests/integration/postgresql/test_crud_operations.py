"""Test real PostgreSQL persistence operations."""

from uuid import UUID, uuid4

import pytest
from sqlalchemy import select
from sqlalchemy.engine import Connection, Engine
from sqlalchemy.exc import DBAPIError

from app.models.project import Project
from app.models.user import User

pytestmark = pytest.mark.integration

users = User.__table__
projects = Project.__table__


def insert_user(
    connection: Connection,
) -> UUID:
    user_id = uuid4()

    connection.execute(
        users.insert().values(
            id=user_id,
            email=f"test-{user_id}@example.invalid",
            full_name="Integration Test User",
        )
    )

    return user_id


@pytest.fixture
def created_user(
    db_connection: Connection,
) -> UUID:
    return insert_user(db_connection)


def test_create_user(
    db_connection: Connection,
    created_user: UUID,
) -> None:
    result = db_connection.execute(
        select(users.c.id).where(users.c.id == created_user)
    ).scalar_one()

    assert result == created_user


def test_read_user(
    db_connection: Connection,
    created_user: UUID,
) -> None:
    result = db_connection.execute(
        select(users.c.full_name).where(users.c.id == created_user)
    ).scalar_one()

    assert result == "Integration Test User"


def test_update_user(
    db_connection: Connection,
    created_user: UUID,
) -> None:
    db_connection.execute(
        users.update().where(users.c.id == created_user).values(full_name="Updated Test User")
    )

    result = db_connection.execute(
        select(users.c.full_name).where(users.c.id == created_user)
    ).scalar_one()

    assert result == "Updated Test User"


def test_create_project(
    db_connection: Connection,
    created_user: UUID,
) -> None:
    project_id = uuid4()

    db_connection.execute(
        projects.insert().values(
            id=project_id,
            project_name="SEO Integration Test",
            description="Temporary test project",
            owner_user_id=created_user,
            status="active",
        )
    )

    result = db_connection.execute(
        select(projects.c.owner_user_id).where(projects.c.id == project_id)
    ).scalar_one()

    assert result == created_user


def test_delete_user_is_denied(
    db_connection: Connection,
    created_user: UUID,
) -> None:
    with pytest.raises(DBAPIError) as error, db_connection.begin_nested():
        db_connection.execute(users.delete().where(users.c.id == created_user))

    assert getattr(error.value.orig, "sqlstate", None) == "42501"

    result = db_connection.execute(
        select(users.c.id).where(users.c.id == created_user)
    ).scalar_one()

    assert result == created_user


def test_transaction_rollback(
    pg_engine: Engine,
) -> None:
    with pg_engine.connect() as connection:
        transaction = connection.begin()

        try:
            user_id = insert_user(connection)

            assert (
                connection.execute(select(users.c.id).where(users.c.id == user_id)).scalar_one()
                == user_id
            )

        finally:
            transaction.rollback()

    with pg_engine.connect() as connection:
        result = connection.execute(
            select(users.c.id).where(users.c.id == user_id)
        ).scalar_one_or_none()

        assert result is None
