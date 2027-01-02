"""Project-level application access control service."""

from collections.abc import Callable
from datetime import UTC, datetime

from app.domain.exceptions import DomainError
from app.domain.membership import (
    ProjectMembership,
    require_aware_datetime,
)
from app.domain.project import ProjectEntity
from app.domain.unit_of_work import (
    UnitOfWork,
    UnitOfWorkFactory,
)
from app.services.commands import (
    InvalidServiceRequestError,
    ProjectAccessRequest,
)
from app.services.identity_service import (
    require_active_identity,
)
from app.services.results import ProjectAccessResult


class ProjectAccessDeniedError(DomainError):
    """Raised when requested project access is unavailable."""

    code = "PROJECT_ACCESS_DENIED"

    def __init__(self) -> None:
        super().__init__("Project access is not authorized.")


def utc_now() -> datetime:
    """Return trusted application evaluation time."""
    return datetime.now(UTC)


def require_project_access(
    uow: UnitOfWork,
    request: ProjectAccessRequest,
    now: datetime,
) -> ProjectAccessResult:
    """Validate project access within an existing transaction."""
    if not isinstance(request, ProjectAccessRequest):
        raise InvalidServiceRequestError("Project access request is required.")

    require_aware_datetime(now)

    actor = require_active_identity(
        uow.users,
        request.actor,
    )

    project = uow.projects.get_by_scope(request.scope)

    if not isinstance(project, ProjectEntity) or project.scope != request.scope:
        raise ProjectAccessDeniedError()

    project.require_active()

    membership = uow.memberships.get_for_user(
        request.scope,
        actor.user_id,
    )

    if not isinstance(
        membership,
        ProjectMembership,
    ):
        raise ProjectAccessDeniedError()

    role = membership.require_membership(
        actor,
        request.scope,
        now,
    )

    return ProjectAccessResult(
        actor=actor,
        project=project,
        membership=membership,
        role=role,
    )


class ProjectAccessService:
    """Coordinate project identity and membership validation."""

    def __init__(
        self,
        unit_of_work_factory: UnitOfWorkFactory,
        clock: Callable[[], datetime] = utc_now,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._clock = clock

    def resolve(
        self,
        request: ProjectAccessRequest,
    ) -> ProjectAccessResult:
        if not isinstance(
            request,
            ProjectAccessRequest,
        ):
            raise InvalidServiceRequestError("Project access request is required.")

        now = self._clock()

        with self._unit_of_work_factory() as uow:
            return require_project_access(
                uow,
                request,
                now,
            )
