"""Framework-independent user identity rules."""

from dataclasses import dataclass
from uuid import UUID

from app.domain.exceptions import (
    DomainError,
    InvalidIdentifierError,
)


class InvalidIdentityError(DomainError):
    """Raised when identity attributes are invalid."""

    code = "INVALID_IDENTITY"


class IdentityInactiveError(DomainError):
    """Raised when an account is not eligible for operations."""

    code = "IDENTITY_INACTIVE"

    def __init__(self) -> None:
        super().__init__("The user identity is not active.")


@dataclass(frozen=True, slots=True)
class UserIdentity:
    """Business identity without authentication credentials."""

    user_id: UUID
    status: str

    def __post_init__(self) -> None:
        if not isinstance(self.user_id, UUID) or self.user_id.int == 0:
            raise InvalidIdentifierError("user_id")

        if not isinstance(self.status, str) or not self.status.strip():
            raise InvalidIdentityError("User status is required.")

    @property
    def is_active(self) -> bool:
        return self.status == "active"

    def require_active(self) -> None:
        if not self.is_active:
            raise IdentityInactiveError()
