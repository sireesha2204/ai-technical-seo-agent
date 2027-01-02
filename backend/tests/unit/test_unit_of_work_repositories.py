"""Verify unit of work repository coordination."""

from unittest.mock import MagicMock, patch
from uuid import uuid4

import pytest
from sqlalchemy.orm import Session

from app.domain.scope import (
    ExecutionScope,
    ProjectScope,
    WebsiteScope,
)
from app.domain.unit_of_work import UnitOfWorkStateError
from app.infrastructure.database.unit_of_work import (
    SqlAlchemyUnitOfWork,
    create_transaction_session,
)

pytestmark = pytest.mark.unit


REPOSITORY_NAMES = (
    "users",
    "projects",
    "memberships",
    "websites",
    "website_authorizations",
    "website_configurations",
    "executions",
)


def test_all_repositories_share_one_session() -> None:
    session = MagicMock(spec=Session)
    factory = MagicMock(return_value=session)

    session.execute.return_value.one_or_none.return_value = None

    project_id = uuid4()
    website_id = uuid4()
    user_id = uuid4()
    execution_id = uuid4()
    authorization_id = uuid4()

    project_scope = ProjectScope(project_id)

    website_scope = WebsiteScope(
        project_id,
        website_id,
    )

    execution_scope = ExecutionScope(
        project_id,
        website_id,
        execution_id,
    )

    with SqlAlchemyUnitOfWork(factory) as uow:
        assert uow.users.get_by_id(user_id) is None

        assert uow.projects.get_by_scope(project_scope) is None

        assert (
            uow.memberships.get_for_user(
                project_scope,
                user_id,
            )
            is None
        )

        assert uow.websites.get_by_scope(website_scope) is None

        assert (
            uow.website_authorizations.get_by_id(
                website_scope,
                authorization_id,
            )
            is None
        )

        assert (
            uow.website_configurations.get_by_version(
                website_scope,
                1,
            )
            is None
        )

        assert uow.executions.get_read_only_snapshot(execution_scope) is None

        assert session.execute.call_count == 7

        factory.assert_called_once_with()
        session.begin.assert_called_once()
        session.commit.assert_not_called()
        session.close.assert_not_called()
        session.flush.assert_not_called()

    session.rollback.assert_called_once()
    session.close.assert_called_once()


@pytest.mark.parametrize(
    "repository_name",
    REPOSITORY_NAMES,
)
def test_repository_requires_active_transaction(
    repository_name: str,
) -> None:
    session = MagicMock(spec=Session)
    factory = MagicMock(return_value=session)

    uow = SqlAlchemyUnitOfWork(factory)

    with pytest.raises(UnitOfWorkStateError):
        getattr(uow, repository_name)

    factory.assert_not_called()

    with uow:
        assert getattr(uow, repository_name) is not None

    with pytest.raises(UnitOfWorkStateError):
        getattr(uow, repository_name)


def test_independent_units_of_work_use_independent_sessions() -> None:
    first_session = MagicMock(spec=Session)
    second_session = MagicMock(spec=Session)

    factory = MagicMock(
        side_effect=[
            first_session,
            second_session,
        ]
    )

    with SqlAlchemyUnitOfWork(factory):
        first_session.begin.assert_called_once()
        second_session.begin.assert_not_called()

    with SqlAlchemyUnitOfWork(factory):
        second_session.begin.assert_called_once()

    assert factory.call_count == 2

    first_session.rollback.assert_called_once()
    first_session.close.assert_called_once()

    second_session.rollback.assert_called_once()
    second_session.close.assert_called_once()


def test_default_session_is_permanently_closed() -> None:
    session = MagicMock(spec=Session)

    with patch("app.infrastructure.database.unit_of_work.get_session_factory") as get_factory:
        get_factory.return_value.return_value = session

        result = create_transaction_session()

        assert result is session

        get_factory.return_value.assert_called_once_with(close_resets_only=False)
