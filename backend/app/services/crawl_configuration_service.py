"""Application service for bounded website crawl settings."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from app.core.config import AppSettings
from app.domain.crawl_configuration import (
    CrawlLimits,
    InvalidCrawlConfigurationError,
    WebsiteCrawlConfiguration,
)
from app.domain.unit_of_work import (
    UnitOfWork,
    UnitOfWorkFactory,
)
from app.services.commands import (
    CrawlEligibilityRequest,
    InvalidServiceRequestError,
)
from app.services.project_access_service import utc_now
from app.services.website_authorization_service import (
    WebsiteAuthorizationResult,
    require_website_read_authorization,
)


@dataclass(frozen=True, slots=True)
class CrawlConfigurationResult:
    """Validated configuration and its authorization context."""

    authorization_context: WebsiteAuthorizationResult
    configuration: WebsiteCrawlConfiguration
    global_limits: CrawlLimits


def build_global_crawl_limits(
    settings: AppSettings,
) -> CrawlLimits:
    """Convert trusted settings into mandatory crawl ceilings."""
    if settings.agent_execution_mode != "read_only":
        raise InvalidCrawlConfigurationError("Only read-only execution is supported.")

    if settings.respect_robots_txt is not True:
        raise InvalidCrawlConfigurationError("Robots.txt compliance cannot be disabled.")

    return CrawlLimits(
        max_pages=settings.crawl_max_pages,
        max_depth=settings.crawl_max_depth,
        request_timeout_seconds=settings.crawl_timeout_seconds,
        requests_per_second=Decimal(str(settings.crawl_requests_per_second)),
    )


def require_crawl_configuration(
    uow: UnitOfWork,
    request: CrawlEligibilityRequest,
    now: datetime,
    global_limits: CrawlLimits,
) -> CrawlConfigurationResult:
    """Evaluate exact configuration within the authorized scope."""
    if not isinstance(
        request,
        CrawlEligibilityRequest,
    ):
        raise InvalidServiceRequestError("Crawl eligibility request is required.")

    authorization_context = require_website_read_authorization(
        uow,
        request,
        now,
    )

    configuration = uow.website_configurations.get_by_version(
        request.scope,
        request.configuration_version,
    )

    if not isinstance(
        configuration,
        WebsiteCrawlConfiguration,
    ):
        raise InvalidCrawlConfigurationError("Website configuration is unavailable.")

    if (
        configuration.scope != request.scope
        or configuration.configuration_version != request.configuration_version
    ):
        raise InvalidCrawlConfigurationError("Website configuration scope or version mismatch.")

    configuration.require_within_policy(
        global_limits,
        authorization_context.authorization,
    )

    return CrawlConfigurationResult(
        authorization_context=authorization_context,
        configuration=configuration,
        global_limits=global_limits,
    )


class CrawlConfigurationService:
    """Coordinate authorized website configuration retrieval."""

    def __init__(
        self,
        unit_of_work_factory: UnitOfWorkFactory,
        settings: AppSettings,
        clock: Callable[[], datetime] = utc_now,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._settings = settings
        self._clock = clock

    def resolve(
        self,
        request: CrawlEligibilityRequest,
    ) -> CrawlConfigurationResult:
        if not isinstance(
            request,
            CrawlEligibilityRequest,
        ):
            raise InvalidServiceRequestError("Crawl eligibility request is required.")

        global_limits = build_global_crawl_limits(self._settings)

        now = self._clock()

        with self._unit_of_work_factory() as uow:
            return require_crawl_configuration(
                uow,
                request,
                now,
                global_limits,
            )
