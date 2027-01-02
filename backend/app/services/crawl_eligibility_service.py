"""Application-level crawl eligibility and policy evaluation."""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from app.core.config import AppSettings
from app.core.permissions.policy_engine import (
    PolicyContext,
    PolicyEngine,
)
from app.core.security.models import (
    OperationType,
    PolicyDecision,
    RiskLevel,
)
from app.domain.crawl_prerequisites import (
    CrawlPrerequisiteResult,
    CrawlPrerequisites,
)
from app.domain.exceptions import DomainError
from app.domain.unit_of_work import UnitOfWorkFactory
from app.services.commands import (
    ActorReference,
    CrawlEligibilityRequest,
    InvalidServiceRequestError,
)
from app.services.crawl_configuration_service import (
    build_global_crawl_limits,
    require_crawl_configuration,
)
from app.services.project_access_service import utc_now


class CrawlEligibilityDeniedError(DomainError):
    """Raised when a requested crawl fails mandatory checks."""

    code = "CRAWL_ELIGIBILITY_DENIED"

    def __init__(self) -> None:
        super().__init__("Crawl request is not eligible for execution.")


@dataclass(frozen=True, slots=True)
class CrawlEligibilityResult:
    """Preliminary evaluated crawl eligibility."""

    prerequisites: CrawlPrerequisiteResult
    policy_decision: PolicyDecision


class CrawlEligibilityService:
    """Coordinate trusted authentication and crawl prerequisites."""

    def __init__(
        self,
        unit_of_work_factory: UnitOfWorkFactory,
        settings: AppSettings,
        verify_authenticated_actor: Callable[[ActorReference], bool],
        clock: Callable[[], datetime] = utc_now,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._settings = settings
        self._verify_authenticated_actor = verify_authenticated_actor
        self._clock = clock
        self._policy_engine = PolicyEngine(settings)

    def evaluate(
        self,
        request: CrawlEligibilityRequest,
    ) -> CrawlEligibilityResult:
        if not isinstance(
            request,
            CrawlEligibilityRequest,
        ):
            raise InvalidServiceRequestError("Crawl eligibility request is required.")

        if self._verify_authenticated_actor(request.actor) is not True:
            raise CrawlEligibilityDeniedError()

        now = self._clock()

        global_limits = build_global_crawl_limits(self._settings)

        with self._unit_of_work_factory() as uow:
            context = require_crawl_configuration(
                uow,
                request,
                now,
                global_limits,
            )

            authorization_context = context.authorization_context

            website_lookup = authorization_context.website_lookup

            project_access = website_lookup.project_access

            prerequisites = CrawlPrerequisites(
                actor=project_access.actor,
                project=project_access.project,
                membership=project_access.membership,
                website=website_lookup.website,
                authorization=authorization_context.authorization,
                configuration=context.configuration,
                global_limits=global_limits,
            ).validate(
                request.target_url,
                now,
            )

            if prerequisites.scope != request.scope:
                raise CrawlEligibilityDeniedError()

            decision = self._policy_engine.evaluate(
                PolicyContext(
                    role=prerequisites.role,
                    operation=OperationType.READ,
                    risk=RiskLevel.R0,
                    authenticated=True,
                    project_access=True,
                    website_authorized=True,
                )
            )

            if decision.allowed is not True:
                raise CrawlEligibilityDeniedError()

            return CrawlEligibilityResult(
                prerequisites=prerequisites,
                policy_decision=decision,
            )
