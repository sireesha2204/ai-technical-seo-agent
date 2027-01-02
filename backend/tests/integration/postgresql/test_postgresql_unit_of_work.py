"""Verify unit of work transactions against PostgreSQL."""

from uuid import UUID, uuid4

import pytest
from sqlalchemy import select, text
from sqlalchemy.engine import Connection
from sqlalchemy.exc import IntegrityError, InvalidRequestError
from sqlalchemy.orm import Session

from app.infrastructure.database.unit_of_work import (
    SqlAlchemyUnitOfWork,
)
from app.models.project import Project
from app.models.user import User

pytestmark = pytest.mark.integration

users = User.__table__
projects = Project.__table__


@pytest.fixture
def transaction_session(
    db_connection: Connection,
) -> Session:
    return Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
        autoflush=False,
        expire_on_commit=False,
        close_resets_only=False,
    )


def insert_user(
    session: Session,
    user_id: UUID,
) -> None:
    session.execute(
        users.insert().values(
            id=user_id,
            email=f"uow-{user_id}@example.invalid",
            full_name="Unit of Work Test User",
            status="active",
        )
    )


def user_exists(
    connection: Connection,
    user_id: UUID,
) -> bool:
    statement = select(users.c.id).where(users.c.id == user_id)

    return connection.execute(statement).scalar_one_or_none() is not None


def test_uow_explicit_commit(
    db_connection: Connection,
    transaction_session: Session,
) -> None:
    user_id = uuid4()

    with SqlAlchemyUnitOfWork(lambda: transaction_session) as uow:
        insert_user(transaction_session, user_id)

        identity = uow.users.get_by_id(user_id)

        assert identity is not None
        assert identity.user_id == user_id

        uow.commit()

    assert user_exists(
        db_connection,
        user_id,
    )


def test_uow_exit_without_commit(
    db_connection: Connection,
    transaction_session: Session,
) -> None:
    user_id = uuid4()

    with SqlAlchemyUnitOfWork(lambda: transaction_session) as uow:
        insert_user(transaction_session, user_id)

        assert uow.users.get_by_id(user_id) is not None

    assert not user_exists(
        db_connection,
        user_id,
    )


def test_uow_explicit_rollback(
    db_connection: Connection,
    transaction_session: Session,
) -> None:
    user_id = uuid4()

    with SqlAlchemyUnitOfWork(lambda: transaction_session) as uow:
        insert_user(transaction_session, user_id)

        uow.rollback()

    assert not user_exists(
        db_connection,
        user_id,
    )


def test_uow_multi_table_rollback(
    db_connection: Connection,
    transaction_session: Session,
) -> None:
    user_id = uuid4()
    project_id = uuid4()

    with (
        pytest.raises(
            RuntimeError,
            match="Synthetic business failure",
        ),
        SqlAlchemyUnitOfWork(lambda: transaction_session),
    ):
        insert_user(transaction_session, user_id)

        transaction_session.execute(
            projects.insert().values(
                id=project_id,
                project_name="Unit of Work Rollback Test",
                description="Temporary integration record",
                owner_user_id=user_id,
                status="active",
            )
        )

        raise RuntimeError("Synthetic business failure")

    assert not user_exists(
        db_connection,
        user_id,
    )

    existing_project = db_connection.execute(
        select(projects.c.id).where(projects.c.id == project_id)
    ).scalar_one_or_none()

    assert existing_project is None


def test_uow_database_constraint_failure(
    db_connection: Connection,
    transaction_session: Session,
) -> None:
    user_id = uuid4()

    with (
        pytest.raises(IntegrityError),
        SqlAlchemyUnitOfWork(lambda: transaction_session),
    ):
        insert_user(transaction_session, user_id)
        insert_user(transaction_session, user_id)

    assert not user_exists(
        db_connection,
        user_id,
    )


def test_uow_closed_repository_cannot_reopen_session(
    transaction_session: Session,
) -> None:
    with SqlAlchemyUnitOfWork(lambda: transaction_session) as uow:
        repository = uow.users

        assert repository.get_by_id(uuid4()) is None

    with pytest.raises(InvalidRequestError):
        repository.get_by_id(uuid4())


def test_uow_independent_read_only_commit(
    db_connection: Connection,
) -> None:
    session = Session(
        bind=db_connection.engine,
        autoflush=False,
        expire_on_commit=False,
        close_resets_only=False,
    )

    with SqlAlchemyUnitOfWork(lambda: session) as uow:
        identity = session.execute(text("SELECT current_database(), current_user")).one()

        assert identity[0] == "seo_agent_test"
        assert identity[1] == "seo_agent_test_app"

        assert session.in_transaction()

        uow.commit()

    assert not session.in_transaction()
