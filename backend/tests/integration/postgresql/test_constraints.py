"""Verify PostgreSQL integrity constraint enforcement."""

from uuid import uuid4

import pytest
from sqlalchemy.engine import Connection
from sqlalchemy.exc import IntegrityError
from sqlalchemy.sql.dml import Insert

from app.models.project import Project
from app.models.user import User

pytestmark = pytest.mark.integration

users = User.__table__
projects = Project.__table__


def assert_rejected(
    connection: Connection,
    statement: Insert,
    sqlstate: str,
) -> None:
    with pytest.raises(IntegrityError) as error, connection.begin_nested():
        connection.execute(statement)

    assert error.value.orig.sqlstate == sqlstate


def test_duplicate_email_rejected(
    db_connection: Connection,
) -> None:
    email = f"unique-{uuid4()}@example.invalid"

    db_connection.execute(
        users.insert().values(
            id=uuid4(),
            email=email,
            full_name="First User",
        )
    )

    assert_rejected(
        db_connection,
        users.insert().values(
            id=uuid4(),
            email=email,
            full_name="Duplicate User",
        ),
        "23505",
    )


def test_duplicate_primary_key_rejected(
    db_connection: Connection,
) -> None:
    user_id = uuid4()

    db_connection.execute(
        users.insert().values(
            id=user_id,
            email=f"first-{uuid4()}@example.invalid",
            full_name="First User",
        )
    )

    assert_rejected(
        db_connection,
        users.insert().values(
            id=user_id,
            email=f"second-{uuid4()}@example.invalid",
            full_name="Duplicate ID",
        ),
        "23505",
    )


def test_null_full_name_rejected(
    db_connection: Connection,
) -> None:
    assert_rejected(
        db_connection,
        users.insert().values(
            id=uuid4(),
            email=f"null-{uuid4()}@example.invalid",
            full_name=None,
        ),
        "23502",
    )


def test_missing_project_status_rejected(
    db_connection: Connection,
) -> None:
    user_id = uuid4()

    db_connection.execute(
        users.insert().values(
            id=user_id,
            email=f"owner-{uuid4()}@example.invalid",
            full_name="Test Owner",
        )
    )

    assert_rejected(
        db_connection,
        projects.insert().values(
            id=uuid4(),
            project_name="Missing Status Test",
            owner_user_id=user_id,
            description="Constraint test",
            status=None,
        ),
        "23502",
    )


def test_invalid_project_status_rejected(
    db_connection: Connection,
) -> None:
    user_id = uuid4()

    db_connection.execute(
        users.insert().values(
            id=user_id,
            email=f"owner-{uuid4()}@example.invalid",
            full_name="Test Owner",
        )
    )

    assert_rejected(
        db_connection,
        projects.insert().values(
            id=uuid4(),
            project_name="Invalid Status Test",
            owner_user_id=user_id,
            description="Constraint test",
            status="invalid_status",
        ),
        "23514",
    )
