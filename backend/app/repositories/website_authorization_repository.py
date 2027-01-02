"""Project and website scoped authorization repository."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security.models import OperationType
from app.domain.exceptions import InvalidIdentifierError, ScopeMismatchError
from app.domain.repository_contracts import WebsiteAuthorizationRepository
from app.domain.scope import WebsiteScope
from app.domain.website_authorization import (
    InvalidAuthorizationError,
    WebsiteAuthorizationGrant,
)
from app.models.website_access import WebsiteAuthorization


def parse_authorized_origins(
    value: object,
) -> frozenset[str]:
    """Decode the supported authorization scope format."""
    if not isinstance(value, dict):
        raise InvalidAuthorizationError("Authorization scope must be an object.")

    if set(value) != {"authorized_origins"}:
        raise InvalidAuthorizationError("Unsupported authorization scope format.")

    origins = value["authorized_origins"]

    if not isinstance(origins, list):
        raise InvalidAuthorizationError("Authorized origins must be an array.")

    if not all(isinstance(origin, str) for origin in origins):
        raise InvalidAuthorizationError("Invalid authorized origin.")

    return frozenset(origins)


def parse_allowed_operations(
    value: object,
) -> frozenset[OperationType]:
    """Decode explicitly permitted operations."""
    if not isinstance(value, list):
        raise InvalidAuthorizationError("Allowed operations must be an array.")

    if not all(isinstance(operation, str) for operation in value):
        raise InvalidAuthorizationError("Invalid allowed operation.")

    try:
        return frozenset(OperationType(operation) for operation in value)
    except ValueError:
        raise InvalidAuthorizationError("Unsupported allowed operation.") from None


class SqlAlchemyWebsiteAuthorizationRepository(WebsiteAuthorizationRepository):
    """Read authorization records without expanding their scope."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_id(
        self,
        scope: WebsiteScope,
        authorization_id: UUID,
    ) -> WebsiteAuthorizationGrant | None:
        if not isinstance(scope, WebsiteScope):
            raise ScopeMismatchError()

        if not isinstance(authorization_id, UUID) or authorization_id.int == 0:
            raise InvalidIdentifierError("authorization_id")

        statement = select(
            WebsiteAuthorization.id,
            WebsiteAuthorization.project_id,
            WebsiteAuthorization.website_id,
            WebsiteAuthorization.authorization_status,
            WebsiteAuthorization.authorized_scope,
            WebsiteAuthorization.allowed_operations,
            WebsiteAuthorization.evidence_reference,
            WebsiteAuthorization.created_at,
            WebsiteAuthorization.verified_at,
            WebsiteAuthorization.expires_at,
            WebsiteAuthorization.revoked_at,
        ).where(
            WebsiteAuthorization.id == authorization_id,
            WebsiteAuthorization.project_id == scope.project_id,
            WebsiteAuthorization.website_id == scope.website_id,
        )

        with self._session.no_autoflush:
            row = self._session.execute(statement).one_or_none()

        if row is None:
            return None

        if (
            row.id != authorization_id
            or row.project_id != scope.project_id
            or row.website_id != scope.website_id
        ):
            raise ScopeMismatchError()

        return WebsiteAuthorizationGrant(
            authorization_id=row.id,
            scope=scope,
            status=row.authorization_status,
            authorized_origins=parse_authorized_origins(row.authorized_scope),
            allowed_operations=parse_allowed_operations(row.allowed_operations),
            evidence_reference=row.evidence_reference,
            created_at=row.created_at,
            verified_at=row.verified_at,
            expires_at=row.expires_at,
            revoked_at=row.revoked_at,
        )
