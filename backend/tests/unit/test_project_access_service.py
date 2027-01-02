"""Project application access control tests."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from app.core.security.models import UserRole
from app.domain.exceptions import DomainError
from app.domain.identity import UserIdentity
from app.domain.membership import (
    MembershipDeniedError,
    ProjectMembership,
)
from app.domain.project import (
    ProjectEntity,
    ProjectStatus,
)
from app.domain.scope import ProjectScope
from app.services.commands import (
    ActorReference,
    InvalidServiceRequestError,
    ProjectAccessRequest,
)
from app.services.project_access_service import (
    ProjectAccessDeniedError,
    ProjectAccessService,
)

pytestmark = pytest.mark.unit

NOW = datetime(2027, 1, 2, 9, 0, tzinfo=UTC)


@pytest.fixture
def request_data() -> ProjectAccessRequest:
    return ProjectAccessRequest(
        actor=ActorReference(uuid4()),
        scope=ProjectScope(uuid4()),
    )


@pytest.fixture
def project(
    request_data: ProjectAccessRequest,
) -> ProjectEntity:
    return ProjectEntity(
        scope=request_data.scope,
        owner_user_id=request_data.actor.user_id,
        project_name="Project Access Test",
        description="Synthetic test project",
        status=ProjectStatus.ACTIVE,
    )


@pytest.fixture
def membership(
    request_data: ProjectAccessRequest,
) -> ProjectMembership:
    return ProjectMembership(
        membership_id=uuid4(),
        scope=request_data.scope,
        user_id=request_data.actor.user_id,
        role=UserRole.SEO_ENGINEER,
        role_is_active=True,
        status="active",
        granted_at=NOW - timedelta(days=1),
        expires_at=NOW + timedelta(days=1),
    )


@pytest.fixture
def uow(
    request_data: ProjectAccessRequest,
    project: ProjectEntity,
    membership: ProjectMembership,
) -> MagicMock:
    mock = MagicMock()
    mock.__enter__.return_value = mock
    mock.__exit__.return_value = False

    mock.users.get_by_id.return_value = UserIdentity(
        request_data.actor.user_id,
        "active",
    )

    mock.projects.get_by_scope.return_value = project

    mock.memberships.get_for_user.return_value = membership

    return mock


@pytest.fixture
def factory(uow: MagicMock) -> MagicMock:
    return MagicMock(return_value=uow)


def test_valid_project_access(
    request_data: ProjectAccessRequest,
    uow: MagicMock,
    factory: MagicMock,
    project: ProjectEntity,
    membership: ProjectMembership,
) -> None:
    clock = MagicMock(return_value=NOW)

    service = ProjectAccessService(
        factory,
        clock=clock,
    )

    result = service.resolve(request_data)

    assert result.project == project
    assert result.membership == membership
    assert result.role is UserRole.SEO_ENGINEER

    clock.assert_called_once_with()
    factory.assert_called_once_with()

    uow.memberships.get_for_user.assert_called_once_with(
        request_data.scope,
        request_data.actor.user_id,
    )

    uow.commit.assert_not_called()
    uow.__exit__.assert_called_once()


def test_missing_project_denied(
    request_data: ProjectAccessRequest,
    uow: MagicMock,
    factory: MagicMock,
) -> None:
    uow.projects.get_by_scope.return_value = None

    service = ProjectAccessService(
        factory,
        clock=lambda: NOW,
    )

    with pytest.raises(ProjectAccessDeniedError):
        service.resolve(request_data)

    uow.memberships.get_for_user.assert_not_called()


def test_missing_membership_denied(
    request_data: ProjectAccessRequest,
    uow: MagicMock,
    factory: MagicMock,
) -> None:
    uow.memberships.get_for_user.return_value = None

    service = ProjectAccessService(
        factory,
        clock=lambda: NOW,
    )

    with pytest.raises(ProjectAccessDeniedError):
        service.resolve(request_data)


def test_cross_project_entity_denied(
    request_data: ProjectAccessRequest,
    uow: MagicMock,
    factory: MagicMock,
    project: ProjectEntity,
) -> None:
    uow.projects.get_by_scope.return_value = replace(
        project,
        scope=ProjectScope(uuid4()),
    )

    service = ProjectAccessService(
        factory,
        clock=lambda: NOW,
    )

    with pytest.raises(ProjectAccessDeniedError):
        service.resolve(request_data)


def test_inactive_project_denied(
    request_data: ProjectAccessRequest,
    uow: MagicMock,
    factory: MagicMock,
    project: ProjectEntity,
) -> None:
    uow.projects.get_by_scope.return_value = replace(
        project,
        status=ProjectStatus.INACTIVE,
    )

    service = ProjectAccessService(
        factory,
        clock=lambda: NOW,
    )

    with pytest.raises(DomainError):
        service.resolve(request_data)

    uow.memberships.get_for_user.assert_not_called()


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("status", "inactive"),
        ("role_is_active", False),
        ("expires_at", NOW),
        ("revoked_at", NOW),
        ("user_id", uuid4()),
        ("role", UserRole.SYSTEM_ADMIN),
    ],
)
def test_ineligible_membership_denied(
    field: str,
    value: object,
    request_data: ProjectAccessRequest,
    uow: MagicMock,
    factory: MagicMock,
    membership: ProjectMembership,
) -> None:
    uow.memberships.get_for_user.return_value = replace(
        membership,
        **{field: value},
    )

    service = ProjectAccessService(
        factory,
        clock=lambda: NOW,
    )

    with pytest.raises(MembershipDeniedError):
        service.resolve(request_data)

    uow.commit.assert_not_called()


def test_invalid_request_rejected(
    factory: MagicMock,
) -> None:
    service = ProjectAccessService(factory)

    with pytest.raises(InvalidServiceRequestError):
        service.resolve(None)

    factory.assert_not_called()
