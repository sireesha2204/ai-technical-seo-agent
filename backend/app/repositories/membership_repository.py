"""SQLAlchemy implementation of scoped membership retrieval."""

from types import MappingProxyType
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security.models import UserRole
from app.domain.exceptions import InvalidIdentifierError
from app.domain.membership import ProjectMembership
from app.domain.repository_contracts import ProjectMembershipRepository
from app.domain.scope import ProjectScope
from app.models.access_control import Role
from app.models.project_member import ProjectMember

PROJECT_ROLE_SCOPE = "PROJECT"

PROJECT_ROLE_CODES = MappingProxyType(
    {
        "SEO_ENGINEER": UserRole.SEO_ENGINEER,
        "WEBSITE_ADMIN": UserRole.WEBSITE_ADMIN,
        "MANAGER": UserRole.MANAGER,
        "VIEWER": UserRole.VIEWER,
    }
)


class SqlAlchemyProjectMembershipRepository(ProjectMembershipRepository):
    """Retrieve membership and explicitly scoped role information."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_for_user(
        self,
        scope: ProjectScope,
        user_id: UUID,
    ) -> ProjectMembership | None:
        if not isinstance(scope, ProjectScope):
            raise InvalidIdentifierError("project_id")

        if not isinstance(user_id, UUID) or user_id.int == 0:
            raise InvalidIdentifierError("user_id")

        statement = (
            select(
                ProjectMember.id,
                ProjectMember.project_id,
                ProjectMember.user_id,
                ProjectMember.status,
                ProjectMember.granted_at,
                ProjectMember.expires_at,
                ProjectMember.revoked_at,
                Role.role_code,
                Role.scope_type,
                Role.is_active.label("role_is_active"),
            )
            .join(
                Role,
                Role.id == ProjectMember.role_id,
            )
            .where(
                ProjectMember.project_id == scope.project_id,
                ProjectMember.user_id == user_id,
                Role.scope_type == PROJECT_ROLE_SCOPE,
                Role.role_code.in_(tuple(PROJECT_ROLE_CODES)),
            )
        )

        with self._session.no_autoflush:
            row = self._session.execute(statement).one_or_none()

        if row is None:
            return None

        if row.scope_type != PROJECT_ROLE_SCOPE:
            return None

        role = PROJECT_ROLE_CODES.get(row.role_code)

        if role is None:
            return None

        return ProjectMembership(
            membership_id=row.id,
            scope=ProjectScope(row.project_id),
            user_id=row.user_id,
            role=role,
            role_is_active=row.role_is_active,
            status=row.status,
            granted_at=row.granted_at,
            expires_at=row.expires_at,
            revoked_at=row.revoked_at,
        )
