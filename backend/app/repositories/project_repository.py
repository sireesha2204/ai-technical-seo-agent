"""SQLAlchemy implementation of scoped project retrieval."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.exceptions import InvalidIdentifierError
from app.domain.project import ProjectEntity, ProjectStatus
from app.domain.repository_contracts import ProjectRepository
from app.domain.scope import ProjectScope
from app.models.project import Project


class SqlAlchemyProjectRepository(ProjectRepository):
    """Retrieve project records as domain entities."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_scope(self, scope: ProjectScope) -> ProjectEntity | None:
        if not isinstance(scope, ProjectScope):
            raise InvalidIdentifierError("project_id")

        statement = select(
            Project.id,
            Project.project_name,
            Project.description,
            Project.owner_user_id,
            Project.status,
        ).where(
            Project.id == scope.project_id,
        )

        with self._session.no_autoflush:
            row = self._session.execute(statement).one_or_none()

        if row is None:
            return None

        return ProjectEntity(
            scope=ProjectScope(row.id),
            owner_user_id=row.owner_user_id,
            project_name=row.project_name,
            description=row.description,
            status=ProjectStatus(row.status),
        )
