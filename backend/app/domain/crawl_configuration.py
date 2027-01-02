"""Website crawl configuration and policy ceiling rules."""

from dataclasses import dataclass
from decimal import Decimal

from app.core.security.scope_validator import ScopeValidator
from app.core.security.url_validator import URLValidationError
from app.domain.exceptions import DomainError, ScopeMismatchError
from app.domain.scope import WebsiteScope
from app.domain.website_authorization import WebsiteAuthorizationGrant


class InvalidCrawlConfigurationError(DomainError):
    """Raised for invalid crawl configuration values."""

    code = "INVALID_CRAWL_CONFIGURATION"


class CrawlLimitExceededError(DomainError):
    """Raised when configuration exceeds policy limits."""

    code = "CRAWL_LIMIT_EXCEEDED"


class CrawlOriginNotAuthorizedError(DomainError):
    """Raised when resource origins exceed authorization scope."""

    code = "CRAWL_ORIGIN_NOT_AUTHORIZED"


@dataclass(frozen=True, slots=True)
class CrawlLimits:
    """Validated numerical limits for website crawling."""

    max_pages: int
    max_depth: int
    request_timeout_seconds: int
    requests_per_second: Decimal

    def __post_init__(self) -> None:
        for field, value, minimum in (
            ("max_pages", self.max_pages, 1),
            ("max_depth", self.max_depth, 0),
            (
                "request_timeout_seconds",
                self.request_timeout_seconds,
                1,
            ),
        ):
            if not isinstance(value, int) or isinstance(value, bool) or value < minimum:
                raise InvalidCrawlConfigurationError(f"Invalid crawl limit: {field}.")

        if (
            not isinstance(self.requests_per_second, Decimal)
            or not self.requests_per_second.is_finite()
            or self.requests_per_second <= 0
        ):
            raise InvalidCrawlConfigurationError("Request rate must be a positive finite decimal.")

    def require_within(
        self,
        maximum: "CrawlLimits",
    ) -> None:
        for field, proposed, allowed in (
            (
                "max_pages",
                self.max_pages,
                maximum.max_pages,
            ),
            (
                "max_depth",
                self.max_depth,
                maximum.max_depth,
            ),
            (
                "request_timeout_seconds",
                self.request_timeout_seconds,
                maximum.request_timeout_seconds,
            ),
            (
                "requests_per_second",
                self.requests_per_second,
                maximum.requests_per_second,
            ),
        ):
            if proposed > allowed:
                raise CrawlLimitExceededError(f"Crawl limit exceeds policy: {field}.")


@dataclass(frozen=True, slots=True)
class WebsiteCrawlConfiguration:
    """Validated crawl settings for a specific website."""

    scope: WebsiteScope
    configuration_version: int
    limits: CrawlLimits
    respect_robots_txt: bool
    allowed_resource_origins: frozenset[str]

    def __post_init__(self) -> None:
        if not isinstance(self.scope, WebsiteScope):
            raise InvalidCrawlConfigurationError("Website scope is required.")

        if (
            not isinstance(self.configuration_version, int)
            or isinstance(self.configuration_version, bool)
            or self.configuration_version < 1
        ):
            raise InvalidCrawlConfigurationError("Invalid configuration version.")

        if not isinstance(self.limits, CrawlLimits):
            raise InvalidCrawlConfigurationError("Valid crawl limits are required.")

        if self.respect_robots_txt is not True:
            raise InvalidCrawlConfigurationError("Robots.txt compliance is mandatory.")

        if not isinstance(self.allowed_resource_origins, frozenset):
            raise InvalidCrawlConfigurationError("Resource origins must be immutable.")

        validator = ScopeValidator()

        for origin in self.allowed_resource_origins:
            if not isinstance(origin, str):
                raise InvalidCrawlConfigurationError("Invalid resource origin.")

            try:
                canonical = validator.get_origin(origin)
            except URLValidationError:
                raise InvalidCrawlConfigurationError("Invalid resource origin.") from None

            if canonical != origin:
                raise InvalidCrawlConfigurationError("Resource origins must be canonical.")

    def require_within_policy(
        self,
        maximum: CrawlLimits,
        authorization: WebsiteAuthorizationGrant,
    ) -> None:
        if self.scope != authorization.scope:
            raise ScopeMismatchError()

        self.limits.require_within(maximum)

        if not self.allowed_resource_origins.issubset(authorization.authorized_origins):
            raise CrawlOriginNotAuthorizedError("Resource origins exceed authorization scope.")
