"""Verify live PostgreSQL foreign key enforcement."""

from uuid import uuid4

import pytest
from sqlalchemy import select
from sqlalchemy.engine import Connection
from sqlalchemy.exc import IntegrityError

from app.models.project import Project
from app.models.user import User

pytestmark = pytest.mark.integration

users = User.__table__
projects = Project.__table__


def test_project_rejects_unknown_owner(
    db_connection: Connection,
) -> None:
    with pytest.raises(IntegrityError) as error, db_connection.begin_nested():
        db_connection.execute(
            projects.insert().values(
                id=uuid4(),
                project_name="Invalid Owner Test",
                owner_user_id=uuid4(),
                description="Foreign key test",
                status="active",
            )
        )

    assert error.value.orig.sqlstate == "23503"

    assert error.value.orig.diag.constraint_name == ("fk_projects_owner_user_id_users")


def test_project_owner_update_rejects_unknown_user(
    db_connection: Connection,
) -> None:
    user_id = uuid4()
    project_id = uuid4()

    db_connection.execute(
        users.insert().values(
            id=user_id,
            email=f"fk-{user_id}@example.invalid",
            full_name="Foreign Key Test User",
        )
    )

    db_connection.execute(
        projects.insert().values(
            id=project_id,
            project_name="Owner Update Test",
            owner_user_id=user_id,
            description="Foreign key update test",
            status="active",
        )
    )

    with pytest.raises(IntegrityError) as error, db_connection.begin_nested():
        db_connection.execute(
            projects.update().where(projects.c.id == project_id).values(owner_user_id=uuid4())
        )

    assert error.value.orig.sqlstate == "23503"

    assert error.value.orig.diag.constraint_name == ("fk_projects_owner_user_id_users")

    owner = db_connection.execute(
        select(projects.c.owner_user_id).where(projects.c.id == project_id)
    ).scalar_one()

    assert owner == user_id


def test_all_foreign_keys_are_validated(
    db_connection: Connection,
) -> None:
    result = db_connection.exec_driver_sql(
        """
        SELECT
            COUNT(*),
            COUNT(*) FILTER (WHERE convalidated)
        FROM pg_constraint
        WHERE contype = 'f'
        AND connamespace = 'public'::regnamespace
        """
    ).one()

    assert tuple(result) == (62, 62)


def test_foreign_key_delete_restrictions(
    db_connection: Connection,
) -> None:
    result = db_connection.exec_driver_sql(
        """
        SELECT
            COUNT(*),
            COUNT(*) FILTER (WHERE confdeltype = 'r')
        FROM pg_constraint
        WHERE contype = 'f'
        AND connamespace = 'public'::regnamespace
        """
    ).one()

    assert tuple(result) == (62, 62)
