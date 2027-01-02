"""Scoped website crawl configuration repository."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.crawl_configuration import (
    CrawlLimits,
    WebsiteCrawlConfiguration,
)
from app.domain.exceptions import DomainError, ScopeMismatchError
from app.domain.repository_contracts import WebsiteConfigurationRepository
from app.domain.scope import WebsiteScope
from app.models.website_access import WebsiteConfiguration


class InvalidStoredConfigurationError(DomainError):
    """Raised when persisted configuration is unsupported."""

    code = "INVALID_STORED_CONFIGURATION"


class SqlAlchemyWebsiteConfigurationRepository(WebsiteConfigurationRepository):
    """Retrieve exact and immutable website configuration versions."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_version(
        self,
        scope: WebsiteScope,
        configuration_version: int,
    ) -> WebsiteCrawlConfiguration | None:
        if not isinstance(scope, WebsiteScope):
            raise ScopeMismatchError()

        if (
            isinstance(configuration_version, bool)
            or not isinstance(configuration_version, int)
            or not 1 <= configuration_version <= 2147483647
        ):
            raise InvalidStoredConfigurationError("Invalid configuration version.")

        statement = select(
            WebsiteConfiguration.project_id,
            WebsiteConfiguration.website_id,
            WebsiteConfiguration.configuration_version,
            WebsiteConfiguration.crawl_max_pages,
            WebsiteConfiguration.crawl_max_depth,
            WebsiteConfiguration.request_timeout_seconds,
            WebsiteConfiguration.requests_per_second,
            WebsiteConfiguration.respect_robots_txt,
            WebsiteConfiguration.allowed_resource_origins,
            WebsiteConfiguration.execution_mode,
            WebsiteConfiguration.configuration_data,
        ).where(
            WebsiteConfiguration.project_id == scope.project_id,
            WebsiteConfiguration.website_id == scope.website_id,
            WebsiteConfiguration.configuration_version == configuration_version,
        )

        with self._session.no_autoflush:
            row = self._session.execute(statement).one_or_none()

        if row is None:
            return None

        if (
            row.project_id != scope.project_id
            or row.website_id != scope.website_id
            or row.configuration_version != configuration_version
        ):
            raise ScopeMismatchError()

        if row.execution_mode != "read_only":
            raise InvalidStoredConfigurationError("Unsupported execution mode.")

        if row.configuration_data != {}:
            raise InvalidStoredConfigurationError("Unsupported additional configuration.")

        if row.respect_robots_txt is not True:
            raise InvalidStoredConfigurationError("Robots compliance is mandatory.")

        origins = row.allowed_resource_origins

        if not isinstance(origins, list):
            raise InvalidStoredConfigurationError("Resource origins must be an array.")

        if not all(isinstance(origin, str) for origin in origins):
            raise InvalidStoredConfigurationError("Invalid resource origin.")

        limits = CrawlLimits(
            max_pages=row.crawl_max_pages,
            max_depth=row.crawl_max_depth,
            request_timeout_seconds=row.request_timeout_seconds,
            requests_per_second=row.requests_per_second,
        )

        return WebsiteCrawlConfiguration(
            scope=scope,
            configuration_version=row.configuration_version,
            limits=limits,
            respect_robots_txt=row.respect_robots_txt,
            allowed_resource_origins=frozenset(origins),
        )
