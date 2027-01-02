"""Explicit website authorization eligibility rules."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from app.core.security.models import OperationType
from app.core.security.scope_validator import ScopeValidator
from app.core.security.scope_validator import WebsiteScope as AuthorizedOriginScope
from app.core.security.url_validator import URLValidationError
from app.domain.exceptions import (
    DomainError,
    InvalidIdentifierError,
    ScopeMismatchError,
)
from app.domain.scope import WebsiteScope
from app.domain.website import WebsiteEntity


class InvalidAuthorizationError(DomainError):
    """Raised for invalid authorization data."""

    code = "INVALID_WEBSITE_AUTHORIZATION"


class WebsiteAuthorizationDeniedError(DomainError):
    """Raised when website authorization is insufficient."""

    code = "WEBSITE_AUTHORIZATION_DENIED"

    def __init__(self) -> None:
        super().__init__("Website authorization does not permit the operation.")


def require_aware_datetime(value: datetime) -> None:
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise InvalidAuthorizationError("Timezone-aware datetime is required.")


@dataclass(frozen=True, slots=True)
class WebsiteAuthorizationGrant:
    """Authorization evidence and explicitly permitted operations."""

    authorization_id: UUID
    scope: WebsiteScope
    status: str
    authorized_origins: frozenset[str]
    allowed_operations: frozenset[OperationType]
    evidence_reference: str
    created_at: datetime
    verified_at: datetime | None = None
    expires_at: datetime | None = None
    revoked_at: datetime | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.authorization_id, UUID) or self.authorization_id.int == 0:
            raise InvalidIdentifierError("authorization_id")

        if not isinstance(self.scope, WebsiteScope):
            raise InvalidAuthorizationError("Website scope is required.")

        if not isinstance(self.status, str) or not self.status.strip():
            raise InvalidAuthorizationError("Authorization status is required.")

        if not isinstance(self.evidence_reference, str) or not self.evidence_reference.strip():
            raise InvalidAuthorizationError("Evidence reference is required.")

        if not isinstance(self.authorized_origins, frozenset):
            raise InvalidAuthorizationError("Authorized origins must be immutable.")

        if not isinstance(self.allowed_operations, frozenset):
            raise InvalidAuthorizationError("Allowed operations must be immutable.")

        validator = ScopeValidator()

        for origin in self.authorized_origins:
            if not isinstance(origin, str):
                raise InvalidAuthorizationError("Invalid authorized origin.")

            try:
                normalized = validator.get_origin(origin)
            except URLValidationError:
                raise InvalidAuthorizationError("Invalid authorized origin.") from None

            if normalized != origin:
                raise InvalidAuthorizationError("Authorized origins must be canonical.")

        for operation in self.allowed_operations:
            if not isinstance(operation, OperationType):
                raise InvalidAuthorizationError("Invalid authorized operation.")

        require_aware_datetime(self.created_at)

        for value in (
            self.verified_at,
            self.expires_at,
            self.revoked_at,
        ):
            if value is not None:
                require_aware_datetime(value)

        if self.verified_at is not None and self.verified_at < self.created_at:
            raise InvalidAuthorizationError("Verification cannot precede creation.")

        if (
            self.expires_at is not None
            and self.verified_at is not None
            and self.expires_at <= self.verified_at
        ):
            raise InvalidAuthorizationError("Expiration must follow verification.")

        if self.revoked_at is not None and self.revoked_at < self.created_at:
            raise InvalidAuthorizationError("Revocation cannot precede creation.")

    def require_operation(
        self,
        website: WebsiteEntity,
        operation: OperationType,
        target_url: str,
        now: datetime,
    ) -> str:
        require_aware_datetime(now)

        if website.scope != self.scope:
            raise ScopeMismatchError()

        website.require_active()

        if self.status != "verified":
            raise WebsiteAuthorizationDeniedError()

        if self.verified_at is None or now < self.verified_at:
            raise WebsiteAuthorizationDeniedError()

        if self.revoked_at is not None:
            raise WebsiteAuthorizationDeniedError()

        if self.expires_at is not None and now >= self.expires_at:
            raise WebsiteAuthorizationDeniedError()

        if not isinstance(operation, OperationType):
            raise WebsiteAuthorizationDeniedError()

        if operation not in self.allowed_operations:
            raise WebsiteAuthorizationDeniedError()

        if website.normalized_origin not in self.authorized_origins:
            raise WebsiteAuthorizationDeniedError()

        decision = ScopeValidator().validate(
            target_url,
            AuthorizedOriginScope(authorized_origins=self.authorized_origins),
        )

        if not decision.allowed or decision.normalized_url is None:
            raise WebsiteAuthorizationDeniedError()

        return decision.normalized_url
