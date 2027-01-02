"""Project membership access eligibility rules."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from app.core.security.models import UserRole
from app.domain.exceptions import (
    DomainError,
    InvalidIdentifierError,
    ScopeMismatchError,
)
from app.domain.identity import UserIdentity
from app.domain.scope import ProjectScope


class InvalidMembershipError(DomainError):
    """Raised for invalid membership data."""

    code = "INVALID_MEMBERSHIP"


class MembershipDeniedError(DomainError):
    """Raised when membership is not eligible for access."""

    code = "MEMBERSHIP_DENIED"

    def __init__(self) -> None:
        super().__init__("Project membership is not eligible for access.")


def require_aware_datetime(value: datetime) -> None:
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise InvalidMembershipError("Timezone-aware datetime is required.")


@dataclass(frozen=True, slots=True)
class ProjectMembership:
    """Project-scoped membership and resolved role information."""

    membership_id: UUID
    scope: ProjectScope
    user_id: UUID
    role: UserRole
    role_is_active: bool
    status: str
    granted_at: datetime
    expires_at: datetime | None = None
    revoked_at: datetime | None = None

    def __post_init__(self) -> None:
        for field, value in (
            ("membership_id", self.membership_id),
            ("user_id", self.user_id),
        ):
            if not isinstance(value, UUID) or value.int == 0:
                raise InvalidIdentifierError(field)

        if not isinstance(self.scope, ProjectScope):
            raise InvalidMembershipError("Project scope is required.")

        if not isinstance(self.role, UserRole):
            raise InvalidMembershipError("Invalid membership role.")

        if not isinstance(self.role_is_active, bool):
            raise InvalidMembershipError("Invalid role activity.")

        if not isinstance(self.status, str) or not self.status.strip():
            raise InvalidMembershipError("Membership status is required.")

        require_aware_datetime(self.granted_at)

        if self.expires_at is not None:
            require_aware_datetime(self.expires_at)

            if self.expires_at <= self.granted_at:
                raise InvalidMembershipError("Expiration must follow the grant time.")

        if self.revoked_at is not None:
            require_aware_datetime(self.revoked_at)

            if self.revoked_at < self.granted_at:
                raise InvalidMembershipError("Revocation cannot precede the grant time.")

    def require_membership(
        self,
        actor: UserIdentity,
        expected_scope: ProjectScope,
        now: datetime,
    ) -> UserRole:
        require_aware_datetime(now)
        actor.require_active()

        if self.scope != expected_scope:
            raise ScopeMismatchError()

        if actor.user_id != self.user_id:
            raise MembershipDeniedError()

        if self.role == UserRole.SYSTEM_ADMIN:
            raise MembershipDeniedError()

        if not self.role_is_active:
            raise MembershipDeniedError()

        if self.status != "active":
            raise MembershipDeniedError()

        if now < self.granted_at:
            raise MembershipDeniedError()

        if self.revoked_at is not None:
            raise MembershipDeniedError()

        if self.expires_at is not None and now >= self.expires_at:
            raise MembershipDeniedError()

        return self.role
