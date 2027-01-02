"""Explicit mappings for evaluated website crawl results."""

from app.api.response_mappers import (
    ResponseMappingError,
    map_project_response,
    map_website_response,
)
from app.core.security.models import OperationType
from app.schemas.crawl_configuration import CrawlConfigurationResponse
from app.schemas.crawl_eligibility import (
    CrawlEligibilityResponse,
    CrawlLimitsResponse,
)
from app.schemas.website_authorization import WebsiteReadAuthorizationResponse
from app.services.commands import CrawlEligibilityRequest
from app.services.crawl_configuration_service import CrawlConfigurationResult
from app.services.crawl_eligibility_service import CrawlEligibilityService
from app.services.website_authorization_service import WebsiteAuthorizationResult


def map_read_authorization_response(
    result: WebsiteAuthorizationResult,
) -> WebsiteReadAuthorizationResponse:
    grant = result.authorization
    website = result.website_lookup.website

    map_project_response(result.website_lookup.project_access)
    map_website_response(result.website_lookup)

    if grant.scope != website.scope:
        raise ResponseMappingError("Authorization response scope mismatch.")

    if (
        grant.status != "verified"
        or grant.verified_at is None
        or grant.revoked_at is not None
        or OperationType.READ not in grant.allowed_operations
    ):
        raise ResponseMappingError("Invalid read authorization result.")

    return WebsiteReadAuthorizationResponse(
        project_id=grant.scope.project_id,
        website_id=grant.scope.website_id,
        authorization_id=grant.authorization_id,
        authorization_status="verified",
        operation="read",
        verified_at=grant.verified_at,
        expires_at=grant.expires_at,
    )


def map_crawl_configuration_response(
    result: CrawlConfigurationResult,
) -> CrawlConfigurationResponse:
    configuration = result.configuration
    authorization = result.authorization_context.authorization

    map_read_authorization_response(result.authorization_context)

    if configuration.scope != authorization.scope:
        raise ResponseMappingError("Configuration response scope mismatch.")

    configuration.require_within_policy(
        result.global_limits,
        authorization,
    )

    limits = configuration.limits

    return CrawlConfigurationResponse(
        project_id=configuration.scope.project_id,
        website_id=configuration.scope.website_id,
        configuration_version=configuration.configuration_version,
        crawl_max_pages=limits.max_pages,
        crawl_max_depth=limits.max_depth,
        request_timeout_seconds=limits.request_timeout_seconds,
        requests_per_second=limits.requests_per_second,
        respect_robots_txt=configuration.respect_robots_txt,
        allowed_resource_origins=tuple(sorted(configuration.allowed_resource_origins)),
        execution_mode="read_only",
    )


def evaluate_crawl_response(
    service: CrawlEligibilityService,
    request: CrawlEligibilityRequest,
) -> CrawlEligibilityResponse:
    """Evaluate and map one request without mixing separate results."""

    result = service.evaluate(request)

    if result.prerequisites.scope != request.scope:
        raise ResponseMappingError("Eligibility response scope mismatch.")

    if result.policy_decision.allowed is not True:
        raise ResponseMappingError("Eligibility result is not allowed.")

    limits = result.prerequisites.limits

    return CrawlEligibilityResponse(
        project_id=request.scope.project_id,
        website_id=request.scope.website_id,
        authorization_id=request.authorization_id,
        configuration_version=request.configuration_version,
        status="eligible",
        operation="read",
        execution_mode="read_only",
        limits=CrawlLimitsResponse(
            crawl_max_pages=limits.max_pages,
            crawl_max_depth=limits.max_depth,
            request_timeout_seconds=limits.request_timeout_seconds,
            requests_per_second=limits.requests_per_second,
        ),
    )
