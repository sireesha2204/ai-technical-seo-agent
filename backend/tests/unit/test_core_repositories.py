"""Verify repository queries and domain entity mapping."""

from types import SimpleNamespace
from unittest.mock import MagicMock
from uuid import UUID, uuid4

import pytest
from sqlalchemy.orm import Session

from app.domain.exceptions import InvalidIdentifierError
from app.domain.project import ProjectStatus
from app.domain.scope import ProjectScope
from app.repositories.project_repository import SqlAlchemyProjectRepository
from app.repositories.user_repository import SqlAlchemyUserRepository

pytestmark = pytest.mark.unit


@pytest.fixture
def session() -> MagicMock:
    return MagicMock(spec=Session)


def test_user_identity_mapping(session: MagicMock) -> None:
    user_id = uuid4()

    session.execute.return_value.one_or_none.return_value = SimpleNamespace(
        id=user_id,
        status="active",
    )

    result = SqlAlchemyUserRepository(session).get_by_id(user_id)

    assert result is not None
    assert result.user_id == user_id
    assert result.status == "active"

    statement = session.execute.call_args.args[0]

    assert list(statement.selected_columns.keys()) == ["id", "status"]
    assert user_id in statement.compile().params.values()

    session.commit.assert_not_called()
    session.flush.assert_not_called()


def test_missing_user(session: MagicMock) -> None:
    session.execute.return_value.one_or_none.return_value = None

    assert SqlAlchemyUserRepository(session).get_by_id(uuid4()) is None


def test_inactive_identity_preserved(session: MagicMock) -> None:
    user_id = uuid4()

    session.execute.return_value.one_or_none.return_value = SimpleNamespace(
        id=user_id,
        status="inactive",
    )

    result = SqlAlchemyUserRepository(session).get_by_id(user_id)

    assert result is not None
    assert result.status == "inactive"


def test_zero_user_identifier_rejected(session: MagicMock) -> None:
    with pytest.raises(InvalidIdentifierError):
        SqlAlchemyUserRepository(session).get_by_id(UUID(int=0))

    session.execute.assert_not_called()


def test_project_entity_mapping(session: MagicMock) -> None:
    scope = ProjectScope(uuid4())
    owner_id = uuid4()

    session.execute.return_value.one_or_none.return_value = SimpleNamespace(
        id=scope.project_id,
        owner_user_id=owner_id,
        project_name="Technical SEO Project",
        description="Repository unit test",
        status="active",
    )

    result = SqlAlchemyProjectRepository(session).get_by_scope(scope)

    assert result is not None
    assert result.scope == scope
    assert result.owner_user_id == owner_id
    assert result.project_name == "Technical SEO Project"
    assert result.status is ProjectStatus.ACTIVE

    statement = session.execute.call_args.args[0]

    assert scope.project_id in statement.compile().params.values()

    session.commit.assert_not_called()
    session.flush.assert_not_called()


def test_missing_project(session: MagicMock) -> None:
    session.execute.return_value.one_or_none.return_value = None

    result = SqlAlchemyProjectRepository(session).get_by_scope(ProjectScope(uuid4()))

    assert result is None


def test_invalid_project_status_rejected(session: MagicMock) -> None:
    scope = ProjectScope(uuid4())

    session.execute.return_value.one_or_none.return_value = SimpleNamespace(
        id=scope.project_id,
        owner_user_id=uuid4(),
        project_name="Invalid Status Project",
        description="Repository unit test",
        status="unknown_status",
    )

    with pytest.raises(ValueError):
        SqlAlchemyProjectRepository(session).get_by_scope(scope)


def test_invalid_project_scope_rejected(session: MagicMock) -> None:
    with pytest.raises(InvalidIdentifierError):
        SqlAlchemyProjectRepository(session).get_by_scope(uuid4())

    session.execute.assert_not_called()
