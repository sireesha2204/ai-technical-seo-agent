"""Verify authorization and crawl response mappings."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from app.api.crawl_response_mappers import (
    evaluate_crawl_response,
    map_crawl_configuration_response,
    map_read_authorization_response,
)
from app.api.response_mappers import ResponseMappingError
from app.core.security.models import (
    OperationType,
    PolicyDecision,
    PolicyOutcome,
    UserRole,
)
from app.domain.crawl_configuration import CrawlLimits, WebsiteCrawlConfiguration
from app.domain.crawl_prerequisites import CrawlPrerequisiteResult
from app.domain.exceptions import DomainError
from app.domain.identity import UserIdentity
from app.domain.membership import ProjectMembership
from app.domain.project import ProjectEntity, ProjectStatus
from app.domain.scope import ProjectScope, WebsiteScope
from app.domain.website import (
    WebsiteEntity,
    WebsiteEnvironment,
    WebsiteStatus,
    WebsiteVerificationStatus,
)
from app.domain.website_authorization import WebsiteAuthorizationGrant
from app.services.commands import ActorReference, CrawlEligibilityRequest
from app.services.crawl_configuration_service import CrawlConfigurationResult
from app.services.crawl_eligibility_service import (
    CrawlEligibilityResult,
    CrawlEligibilityService,
)
from app.services.results import ProjectAccessResult, WebsiteLookupResult
from app.services.website_authorization_service import WebsiteAuthorizationResult

pytestmark = pytest.mark.unit

NOW = datetime(2027, 1, 2, 9, tzinfo=UTC)
ORIGIN = "https://example.com"


@pytest.fixture
def authorization_result() -> WebsiteAuthorizationResult:
    actor = UserIdentity(uuid4(), "active")
    project_scope = ProjectScope(uuid4())

    website_scope = WebsiteScope(
        project_scope.project_id,
        uuid4(),
    )

    project = ProjectEntity(
        scope=project_scope,
        owner_user_id=actor.user_id,
        project_name="SEO Test Project",
        description="Synthetic response mapping test",
        status=ProjectStatus.ACTIVE,
    )

    membership = ProjectMembership(
        membership_id=uuid4(),
        scope=project_scope,
        user_id=actor.user_id,
        role=UserRole.SEO_ENGINEER,
        role_is_active=True,
        status="active",
        granted_at=NOW,
    )

    access = ProjectAccessResult(
        actor=actor,
        project=project,
        membership=membership,
        role=UserRole.SEO_ENGINEER,
    )

    website = WebsiteEntity(
        scope=website_scope,
        website_name="Example Website",
        base_url=f"{ORIGIN}/",
        normalized_origin=ORIGIN,
        environment=WebsiteEnvironment.DEVELOPMENT,
        status=WebsiteStatus.ACTIVE,
        verification_status=WebsiteVerificationStatus.VERIFIED,
    )

    grant = WebsiteAuthorizationGrant(
        authorization_id=uuid4(),
        scope=website_scope,
        status="verified",
        authorized_origins=frozenset({ORIGIN}),
        allowed_operations=frozenset({OperationType.READ}),
        evidence_reference="synthetic-evidence",
        created_at=NOW,
        verified_at=NOW,
        expires_at=NOW + timedelta(days=1),
    )

    return WebsiteAuthorizationResult(
        website_lookup=WebsiteLookupResult(access, website),
        authorization=grant,
        normalized_target_url=f"{ORIGIN}/",
    )


@pytest.fixture
def configuration_result(
    authorization_result: WebsiteAuthorizationResult,
) -> CrawlConfigurationResult:
    configuration = WebsiteCrawlConfiguration(
        scope=authorization_result.authorization.scope,
        configuration_version=1,
        limits=CrawlLimits(50, 2, 20, Decimal("0.5")),
        respect_robots_txt=True,
        allowed_resource_origins=frozenset({ORIGIN}),
    )

    return CrawlConfigurationResult(
        authorization_context=authorization_result,
        configuration=configuration,
        global_limits=CrawlLimits(100, 3, 30, Decimal("1")),
    )


@pytest.fixture
def eligibility_request(
    authorization_result: WebsiteAuthorizationResult,
) -> CrawlEligibilityRequest:
    return CrawlEligibilityRequest(
        actor=ActorReference(authorization_result.website_lookup.project_access.actor.user_id),
        scope=authorization_result.authorization.scope,
        authorization_id=authorization_result.authorization.authorization_id,
        configuration_version=1,
        target_url=f"{ORIGIN}/",
    )


@pytest.fixture
def eligibility_service(
    eligibility_request: CrawlEligibilityRequest,
) -> MagicMock:
    service = MagicMock(spec=CrawlEligibilityService)

    service.evaluate.return_value = CrawlEligibilityResult(
        prerequisites=CrawlPrerequisiteResult(
            scope=eligibility_request.scope,
            role=UserRole.SEO_ENGINEER,
            normalized_url=eligibility_request.target_url,
            limits=CrawlLimits(50, 2, 20, Decimal("0.5")),
        ),
        policy_decision=PolicyDecision(
            outcome=PolicyOutcome.ALLOW,
            code="ALLOWED",
            reason="Synthetic test decision",
        ),
    )

    return service


def test_authorization_mapping(
    authorization_result: WebsiteAuthorizationResult,
) -> None:
    result = map_read_authorization_response(authorization_result)

    assert result.authorization_status == "verified"
    assert result.operation == "read"
    assert "evidence_reference" not in result.model_dump()
    assert "allowed_operations" not in result.model_dump()


def test_authorization_scope_mismatch(
    authorization_result: WebsiteAuthorizationResult,
) -> None:
    grant = replace(
        authorization_result.authorization,
        scope=WebsiteScope(uuid4(), uuid4()),
    )

    with pytest.raises(ResponseMappingError):
        map_read_authorization_response(replace(authorization_result, authorization=grant))


def test_revoked_authorization_mapping_rejected(
    authorization_result: WebsiteAuthorizationResult,
) -> None:
    grant = replace(
        authorization_result.authorization,
        revoked_at=NOW + timedelta(seconds=1),
    )

    with pytest.raises(ResponseMappingError):
        map_read_authorization_response(replace(authorization_result, authorization=grant))


def test_missing_read_operation_rejected(
    authorization_result: WebsiteAuthorizationResult,
) -> None:
    grant = replace(
        authorization_result.authorization,
        allowed_operations=frozenset({OperationType.ANALYZE}),
    )

    with pytest.raises(ResponseMappingError):
        map_read_authorization_response(replace(authorization_result, authorization=grant))


def test_configuration_mapping(
    configuration_result: CrawlConfigurationResult,
) -> None:
    result = map_crawl_configuration_response(configuration_result)

    assert result.crawl_max_pages == 50
    assert result.respect_robots_txt is True
    assert result.allowed_resource_origins == (ORIGIN,)


def test_configuration_scope_mismatch(
    configuration_result: CrawlConfigurationResult,
) -> None:
    configuration = replace(
        configuration_result.configuration,
        scope=WebsiteScope(uuid4(), uuid4()),
    )

    with pytest.raises(ResponseMappingError):
        map_crawl_configuration_response(replace(configuration_result, configuration=configuration))


def test_configuration_budget_exceeded(
    configuration_result: CrawlConfigurationResult,
) -> None:
    configuration = replace(
        configuration_result.configuration,
        limits=CrawlLimits(101, 2, 20, Decimal("0.5")),
    )

    with pytest.raises(DomainError):
        map_crawl_configuration_response(replace(configuration_result, configuration=configuration))


def test_unauthorized_resource_origin(
    configuration_result: CrawlConfigurationResult,
) -> None:
    configuration = replace(
        configuration_result.configuration,
        allowed_resource_origins=frozenset({"https://other.example.com"}),
    )

    with pytest.raises(DomainError):
        map_crawl_configuration_response(replace(configuration_result, configuration=configuration))


def test_eligibility_response(
    eligibility_service: MagicMock,
    eligibility_request: CrawlEligibilityRequest,
) -> None:
    result = evaluate_crawl_response(
        eligibility_service,
        eligibility_request,
    )

    eligibility_service.evaluate.assert_called_once_with(eligibility_request)

    assert result.status == "eligible"
    assert result.authorization_id == eligibility_request.authorization_id

    assert "target_url" not in result.model_dump()
    assert "policy_decision" not in result.model_dump()


def test_denied_eligibility_response(
    eligibility_service: MagicMock,
    eligibility_request: CrawlEligibilityRequest,
) -> None:
    result = eligibility_service.evaluate.return_value

    eligibility_service.evaluate.return_value = replace(
        result,
        policy_decision=PolicyDecision(
            outcome=PolicyOutcome.DENY,
            code="DENIED",
            reason="Synthetic denial",
        ),
    )

    with pytest.raises(ResponseMappingError):
        evaluate_crawl_response(
            eligibility_service,
            eligibility_request,
        )


def test_eligibility_scope_mismatch(
    eligibility_service: MagicMock,
    eligibility_request: CrawlEligibilityRequest,
) -> None:
    result = eligibility_service.evaluate.return_value

    eligibility_service.evaluate.return_value = replace(
        result,
        prerequisites=replace(
            result.prerequisites,
            scope=WebsiteScope(uuid4(), uuid4()),
        ),
    )

    with pytest.raises(ResponseMappingError):
        evaluate_crawl_response(
            eligibility_service,
            eligibility_request,
        )


def test_service_failure_propagates(
    eligibility_service: MagicMock,
    eligibility_request: CrawlEligibilityRequest,
) -> None:
    eligibility_service.evaluate.side_effect = RuntimeError("Synthetic service failure")

    with pytest.raises(RuntimeError, match="Synthetic service failure"):
        evaluate_crawl_response(
            eligibility_service,
            eligibility_request,
        )
