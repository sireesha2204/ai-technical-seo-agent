"""Application-level website authorization evaluation."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from app.core.security.models import OperationType
from app.domain.unit_of_work import (
    UnitOfWork,
    UnitOfWorkFactory,
)
from app.domain.website_authorization import (
    WebsiteAuthorizationDeniedError,
    WebsiteAuthorizationGrant,
)
from app.services.commands import (
    CrawlEligibilityRequest,
    InvalidServiceRequestError,
    WebsiteAccessRequest,
)
from app.services.project_access_service import utc_now
from app.services.results import WebsiteLookupResult
from app.services.website_access_service import (
    require_website_lookup,
)


@dataclass(frozen=True, slots=True)
class WebsiteAuthorizationResult:
    """Evaluated website authorization, not an execution permit."""

    website_lookup: WebsiteLookupResult
    authorization: WebsiteAuthorizationGrant
    normalized_target_url: str


def require_website_read_authorization(
    uow: UnitOfWork,
    request: CrawlEligibilityRequest,
    now: datetime,
) -> WebsiteAuthorizationResult:
    """Validate persisted authorization for website retrieval."""
    if not isinstance(
        request,
        CrawlEligibilityRequest,
    ):
        raise InvalidServiceRequestError("Crawl eligibility request is required.")

    website_lookup = require_website_lookup(
        uow,
        WebsiteAccessRequest(
            actor=request.actor,
            scope=request.scope,
        ),
        now,
    )

    if website_lookup.website.scope != request.scope:
        raise WebsiteAuthorizationDeniedError()

    authorization = uow.website_authorizations.get_by_id(
        request.scope,
        request.authorization_id,
    )

    if (
        not isinstance(
            authorization,
            WebsiteAuthorizationGrant,
        )
        or authorization.scope != request.scope
        or authorization.authorization_id != request.authorization_id
    ):
        raise WebsiteAuthorizationDeniedError()

    normalized_target = authorization.require_operation(
        website=website_lookup.website,
        operation=OperationType.READ,
        target_url=request.target_url,
        now=now,
    )

    return WebsiteAuthorizationResult(
        website_lookup=website_lookup,
        authorization=authorization,
        normalized_target_url=normalized_target,
    )


class WebsiteAuthorizationService:
    """Evaluate scoped authorization through one unit of work."""

    def __init__(
        self,
        unit_of_work_factory: UnitOfWorkFactory,
        clock: Callable[[], datetime] = utc_now,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._clock = clock

    def resolve(
        self,
        request: CrawlEligibilityRequest,
    ) -> WebsiteAuthorizationResult:
        if not isinstance(
            request,
            CrawlEligibilityRequest,
        ):
            raise InvalidServiceRequestError("Crawl eligibility request is required.")

        now = self._clock()

        with self._unit_of_work_factory() as uow:
            return require_website_read_authorization(
                uow,
                request,
                now,
            )
