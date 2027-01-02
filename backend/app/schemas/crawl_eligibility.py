"""Read-only crawl eligibility API contracts."""

from typing import Literal

from app.schemas.common import (
    NonZeroUUID,
    PositiveVersion,
    RequestSchema,
    ResponseSchema,
)
from app.schemas.crawl_configuration import (
    CrawlMaxDepth,
    CrawlMaxPages,
    RequestsPerSecond,
    RequestTimeoutSeconds,
)
from app.schemas.website import WebsiteURL


class CrawlEligibilityBody(RequestSchema):
    """External input for evaluating crawl prerequisites."""

    authorization_id: NonZeroUUID
    configuration_version: PositiveVersion
    target_url: WebsiteURL


class CrawlLimitsResponse(ResponseSchema):
    """Effective validated crawl resource limits."""

    crawl_max_pages: CrawlMaxPages
    crawl_max_depth: CrawlMaxDepth
    request_timeout_seconds: RequestTimeoutSeconds
    requests_per_second: RequestsPerSecond


class CrawlEligibilityResponse(ResponseSchema):
    """Result metadata for a successful eligibility evaluation."""

    project_id: NonZeroUUID
    website_id: NonZeroUUID
    authorization_id: NonZeroUUID
    configuration_version: PositiveVersion

    status: Literal["eligible"]
    operation: Literal["read"]
    execution_mode: Literal["read_only"]

    limits: CrawlLimitsResponse
