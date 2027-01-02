"""Project-scoped website lookup application service."""

from collections.abc import Callable
from datetime import datetime

from app.domain.exceptions import DomainError
from app.domain.scope import ProjectScope
from app.domain.unit_of_work import (
    UnitOfWork,
    UnitOfWorkFactory,
)
from app.domain.website import WebsiteEntity
from app.services.commands import (
    InvalidServiceRequestError,
    ProjectAccessRequest,
    WebsiteAccessRequest,
)
from app.services.project_access_service import (
    require_project_access,
    utc_now,
)
from app.services.results import WebsiteLookupResult


class WebsiteAccessDeniedError(DomainError):
    """Raised when scoped website access is unavailable."""

    code = "WEBSITE_ACCESS_DENIED"

    def __init__(self) -> None:
        super().__init__("Website access is not authorized.")


def require_website_lookup(
    uow: UnitOfWork,
    request: WebsiteAccessRequest,
    now: datetime,
) -> WebsiteLookupResult:
    """Retrieve website metadata after project validation."""
    if not isinstance(
        request,
        WebsiteAccessRequest,
    ):
        raise InvalidServiceRequestError("Website access request is required.")

    project_access = require_project_access(
        uow,
        ProjectAccessRequest(
            actor=request.actor,
            scope=ProjectScope(request.scope.project_id),
        ),
        now,
    )

    website = uow.websites.get_by_scope(request.scope)

    if not isinstance(website, WebsiteEntity) or website.scope != request.scope:
        raise WebsiteAccessDeniedError()

    return WebsiteLookupResult(
        project_access=project_access,
        website=website,
    )


class WebsiteAccessService:
    """Coordinate scoped website metadata retrieval."""

    def __init__(
        self,
        unit_of_work_factory: UnitOfWorkFactory,
        clock: Callable[[], datetime] = utc_now,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._clock = clock

    def resolve(
        self,
        request: WebsiteAccessRequest,
    ) -> WebsiteLookupResult:
        if not isinstance(
            request,
            WebsiteAccessRequest,
        ):
            raise InvalidServiceRequestError("Website access request is required.")

        now = self._clock()

        with self._unit_of_work_factory() as uow:
            return require_website_lookup(
                uow,
                request,
                now,
            )
