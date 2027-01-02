"""Verify project membership retrieval against PostgreSQL."""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest
from sqlalchemy import select
from sqlalchemy.engine import Connection
from sqlalchemy.orm import Session

from app.core.security.models import UserRole
from app.domain.identity import UserIdentity
from app.domain.membership import MembershipDeniedError
from app.domain.scope import ProjectScope
from app.models.access_control import Role
from app.models.project import Project
from app.models.project_member import ProjectMember
from app.models.user import User
from app.repositories.membership_repository import (
    SqlAlchemyProjectMembershipRepository,
)

pytestmark = pytest.mark.integration


@dataclass(frozen=True, slots=True)
class MembershipTestData:
    owner_id: UUID
    user_id: UUID
    project_id: UUID
    other_project_id: UUID
    membership_id: UUID


def create_user(connection: Connection) -> UUID:
    user_id = uuid4()

    connection.execute(
        User.__table__.insert().values(
            id=user_id,
            email=f"membership-{user_id}@example.invalid",
            full_name="Membership Test User",
            status="active",
        )
    )

    return user_id


def create_project(connection: Connection, owner_id: UUID) -> UUID:
    project_id = uuid4()

    connection.execute(
        Project.__table__.insert().values(
            id=project_id,
            owner_user_id=owner_id,
            project_name="Membership Test Project",
            description="Temporary integration test data",
            status="active",
        )
    )

    return project_id


@pytest.fixture
def membership_data(
    db_connection: Connection,
    request: pytest.FixtureRequest,
) -> MembershipTestData:
    mode = getattr(request, "param", "active")

    role_id = db_connection.execute(
        select(Role.id).where(
            Role.role_code == "SEO_ENGINEER",
            Role.scope_type == "PROJECT",
            Role.is_active.is_(True),
        )
    ).scalar_one_or_none()

    assert role_id is not None, "Test SEO_ENGINEER role is missing."

    owner_id = create_user(db_connection)
    user_id = create_user(db_connection)

    project_id = create_project(db_connection, owner_id)
    other_project_id = create_project(db_connection, owner_id)

    membership_id = uuid4()

    now = datetime.now(UTC)
    granted_at = now - timedelta(hours=2)

    expires_at = None
    revoked_at = None

    if mode == "expired":
        expires_at = now - timedelta(hours=1)

    if mode == "revoked":
        revoked_at = now - timedelta(minutes=30)

    db_connection.execute(
        ProjectMember.__table__.insert().values(
            id=membership_id,
            project_id=project_id,
            user_id=user_id,
            role_id=role_id,
            granted_by=owner_id,
            status="active",
            granted_at=granted_at,
            expires_at=expires_at,
            revoked_at=revoked_at,
        )
    )

    return MembershipTestData(
        owner_id=owner_id,
        user_id=user_id,
        project_id=project_id,
        other_project_id=other_project_id,
        membership_id=membership_id,
    )


@pytest.fixture
def repository(
    db_connection: Connection,
):
    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        yield SqlAlchemyProjectMembershipRepository(session)


def test_retrieve_active_membership(membership_data, repository) -> None:
    scope = ProjectScope(membership_data.project_id)

    result = repository.get_for_user(scope, membership_data.user_id)

    assert result is not None
    assert result.membership_id == membership_data.membership_id
    assert result.role is UserRole.SEO_ENGINEER

    actor = UserIdentity(
        user_id=membership_data.user_id,
        status="active",
    )

    role = result.require_membership(
        actor,
        scope,
        datetime.now(UTC),
    )

    assert role is UserRole.SEO_ENGINEER


def test_cross_project_membership_rejected(membership_data, repository) -> None:
    result = repository.get_for_user(
        ProjectScope(membership_data.other_project_id),
        membership_data.user_id,
    )

    assert result is None


def test_different_user_membership_rejected(membership_data, repository) -> None:
    result = repository.get_for_user(
        ProjectScope(membership_data.project_id),
        membership_data.owner_id,
    )

    assert result is None


@pytest.mark.parametrize(
    "membership_data",
    ["expired", "revoked"],
    indirect=True,
)
def test_ineligible_membership_denied(membership_data, repository) -> None:
    scope = ProjectScope(membership_data.project_id)

    result = repository.get_for_user(scope, membership_data.user_id)

    assert result is not None

    actor = UserIdentity(
        user_id=membership_data.user_id,
        status="active",
    )

    with pytest.raises(MembershipDeniedError):
        result.require_membership(
            actor,
            scope,
            datetime.now(UTC),
        )
