"""Verify project membership repository isolation and mapping."""

from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import MagicMock
from uuid import UUID, uuid4

import pytest
from sqlalchemy.orm import Session

from app.core.security.models import UserRole
from app.domain.exceptions import InvalidIdentifierError
from app.domain.scope import ProjectScope
from app.repositories.membership_repository import (
    SqlAlchemyProjectMembershipRepository,
)

pytestmark = pytest.mark.unit


@pytest.fixture
def session() -> MagicMock:
    return MagicMock(spec=Session)


@pytest.fixture
def membership_row() -> SimpleNamespace:
    return SimpleNamespace(
        id=uuid4(),
        project_id=uuid4(),
        user_id=uuid4(),
        status="active",
        granted_at=datetime.now(UTC),
        expires_at=None,
        revoked_at=None,
        role_code="SEO_ENGINEER",
        scope_type="PROJECT",
        role_is_active=True,
    )


@pytest.mark.parametrize(
    ("role_code", "expected_role"),
    [
        ("SEO_ENGINEER", UserRole.SEO_ENGINEER),
        ("WEBSITE_ADMIN", UserRole.WEBSITE_ADMIN),
        ("MANAGER", UserRole.MANAGER),
        ("VIEWER", UserRole.VIEWER),
    ],
)
def test_membership_mapping(session, membership_row, role_code, expected_role) -> None:
    membership_row.role_code = role_code

    session.execute.return_value.one_or_none.return_value = membership_row

    repository = SqlAlchemyProjectMembershipRepository(session)

    result = repository.get_for_user(
        ProjectScope(membership_row.project_id),
        membership_row.user_id,
    )

    assert result is not None
    assert result.role is expected_role
    assert result.user_id == membership_row.user_id
    assert result.scope.project_id == membership_row.project_id

    statement = session.execute.call_args.args[0]
    parameters = statement.compile().params.values()

    assert membership_row.project_id in parameters
    assert membership_row.user_id in parameters
    assert "PROJECT" in parameters

    session.commit.assert_not_called()
    session.flush.assert_not_called()


def test_missing_membership(session) -> None:
    session.execute.return_value.one_or_none.return_value = None

    repository = SqlAlchemyProjectMembershipRepository(session)

    assert repository.get_for_user(ProjectScope(uuid4()), uuid4()) is None


def test_inactive_role_preserved(session, membership_row) -> None:
    membership_row.role_is_active = False

    session.execute.return_value.one_or_none.return_value = membership_row

    result = SqlAlchemyProjectMembershipRepository(session).get_for_user(
        ProjectScope(membership_row.project_id),
        membership_row.user_id,
    )

    assert result is not None
    assert result.role_is_active is False


@pytest.mark.parametrize(
    ("role_code", "scope_type"),
    [
        ("SYSTEM_ADMIN", "PROJECT"),
        ("UNKNOWN_ROLE", "PROJECT"),
        ("SEO_ENGINEER", "GLOBAL"),
    ],
)
def test_invalid_roles_rejected(session, membership_row, role_code, scope_type) -> None:
    membership_row.role_code = role_code
    membership_row.scope_type = scope_type

    session.execute.return_value.one_or_none.return_value = membership_row

    result = SqlAlchemyProjectMembershipRepository(session).get_for_user(
        ProjectScope(membership_row.project_id),
        membership_row.user_id,
    )

    assert result is None


def test_invalid_user_id_rejected(session) -> None:
    with pytest.raises(InvalidIdentifierError):
        SqlAlchemyProjectMembershipRepository(session).get_for_user(
            ProjectScope(uuid4()),
            UUID(int=0),
        )

    session.execute.assert_not_called()


def test_revocation_timestamp_preserved(session, membership_row) -> None:
    membership_row.revoked_at = membership_row.granted_at

    session.execute.return_value.one_or_none.return_value = membership_row

    result = SqlAlchemyProjectMembershipRepository(session).get_for_user(
        ProjectScope(membership_row.project_id),
        membership_row.user_id,
    )

    assert result is not None
    assert result.revoked_at == membership_row.revoked_at


def test_expiration_timestamp_preserved(session, membership_row) -> None:
    membership_row.expires_at = membership_row.granted_at + timedelta(hours=1)

    session.execute.return_value.one_or_none.return_value = membership_row

    result = SqlAlchemyProjectMembershipRepository(session).get_for_user(
        ProjectScope(membership_row.project_id),
        membership_row.user_id,
    )

    assert result is not None
    assert result.expires_at == membership_row.expires_at
