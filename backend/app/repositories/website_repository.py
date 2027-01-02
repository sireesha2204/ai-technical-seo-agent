"""SQLAlchemy implementation of project-scoped website retrieval."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.exceptions import InvalidIdentifierError, ScopeMismatchError
from app.domain.repository_contracts import WebsiteRepository
from app.domain.scope import WebsiteScope
from app.domain.website import (
    WebsiteEntity,
    WebsiteEnvironment,
    WebsiteStatus,
    WebsiteVerificationStatus,
)
from app.models.website import Website


class SqlAlchemyWebsiteRepository(WebsiteRepository):
    """Retrieve websites within explicit project scope."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_scope(self, scope: WebsiteScope) -> WebsiteEntity | None:
        if not isinstance(scope, WebsiteScope):
            raise InvalidIdentifierError("website_scope")

        statement = select(
            Website.id,
            Website.project_id,
            Website.website_name,
            Website.base_url,
            Website.normalized_origin,
            Website.environment,
            Website.status,
            Website.verification_status,
        ).where(
            Website.id == scope.website_id,
            Website.project_id == scope.project_id,
        )

        with self._session.no_autoflush:
            row = self._session.execute(statement).one_or_none()

        if row is None:
            return None

        if row.id != scope.website_id or row.project_id != scope.project_id:
            raise ScopeMismatchError()

        return WebsiteEntity(
            scope=WebsiteScope(row.project_id, row.id),
            website_name=row.website_name,
            base_url=row.base_url,
            normalized_origin=row.normalized_origin,
            environment=WebsiteEnvironment(row.environment),
            status=WebsiteStatus(row.status),
            verification_status=WebsiteVerificationStatus(row.verification_status),
        )
