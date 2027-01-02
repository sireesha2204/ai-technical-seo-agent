"""Verify identity and project membership business rules."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from app.core.security.models import UserRole
from app.domain.exceptions import ScopeMismatchError
from app.domain.identity import (
    IdentityInactiveError,
    UserIdentity,
)
from app.domain.membership import (
    InvalidMembershipError,
    MembershipDeniedError,
    ProjectMembership,
)
from app.domain.scope import ProjectScope

pytestmark = pytest.mark.unit

NOW = datetime(2026, 12, 31, 10, 0, tzinfo=UTC)


@pytest.fixture
def membership() -> ProjectMembership:
    return ProjectMembership(
        membership_id=uuid4(),
        scope=ProjectScope(uuid4()),
        user_id=uuid4(),
        role=UserRole.SEO_ENGINEER,
        role_is_active=True,
        status="active",
        granted_at=NOW - timedelta(days=1),
        expires_at=NOW + timedelta(days=1),
    )


def test_active_identity() -> None:
    identity = UserIdentity(uuid4(), "active")

    assert identity.is_active
    identity.require_active()


@pytest.mark.parametrize("status", ["inactive", "unknown"])
def test_ineligible_identity(status: str) -> None:
    identity = UserIdentity(uuid4(), status)

    with pytest.raises(IdentityInactiveError):
        identity.require_active()


def test_valid_membership(
    membership: ProjectMembership,
) -> None:
    actor = UserIdentity(membership.user_id, "active")

    assert (
        membership.require_membership(
            actor,
            membership.scope,
            NOW,
        )
        == UserRole.SEO_ENGINEER
    )


@pytest.mark.parametrize(
    "changes",
    [
        {"status": "inactive"},
        {"status": "unknown"},
        {"role_is_active": False},
        {"role": UserRole.SYSTEM_ADMIN},
        {"expires_at": NOW},
        {"revoked_at": NOW},
        {"granted_at": NOW + timedelta(hours=1)},
    ],
)
def test_membership_denied(
    membership: ProjectMembership,
    changes: dict,
) -> None:
    actor = UserIdentity(membership.user_id, "active")
    modified = replace(membership, **changes)

    with pytest.raises(MembershipDeniedError):
        modified.require_membership(
            actor,
            modified.scope,
            NOW,
        )


def test_wrong_membership_user(
    membership: ProjectMembership,
) -> None:
    actor = UserIdentity(uuid4(), "active")

    with pytest.raises(MembershipDeniedError):
        membership.require_membership(
            actor,
            membership.scope,
            NOW,
        )


def test_wrong_project_scope(
    membership: ProjectMembership,
) -> None:
    actor = UserIdentity(membership.user_id, "active")

    with pytest.raises(ScopeMismatchError):
        membership.require_membership(
            actor,
            ProjectScope(uuid4()),
            NOW,
        )


def test_inactive_member_identity(
    membership: ProjectMembership,
) -> None:
    actor = UserIdentity(membership.user_id, "inactive")

    with pytest.raises(IdentityInactiveError):
        membership.require_membership(
            actor,
            membership.scope,
            NOW,
        )


def test_invalid_membership_expiration(
    membership: ProjectMembership,
) -> None:
    with pytest.raises(InvalidMembershipError):
        replace(
            membership,
            expires_at=membership.granted_at,
        )


def test_naive_membership_datetime(
    membership: ProjectMembership,
) -> None:
    with pytest.raises(InvalidMembershipError):
        replace(
            membership,
            granted_at=NOW.replace(tzinfo=None),
        )
