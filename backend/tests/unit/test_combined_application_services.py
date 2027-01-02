"""Combined application crawl eligibility flow tests."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from app.core.security.models import OperationType, UserRole
from app.domain.crawl_configuration import (
    CrawlLimitExceededError,
    CrawlLimits,
    InvalidCrawlConfigurationError,
    WebsiteCrawlConfiguration,
)
from app.domain.identity import UserIdentity
from app.domain.membership import (
    MembershipDeniedError,
    ProjectMembership,
)
from app.domain.project import ProjectEntity, ProjectStatus
from app.domain.scope import ProjectScope, WebsiteScope
from app.domain.website import (
    WebsiteEntity,
    WebsiteEnvironment,
    WebsiteStatus,
    WebsiteVerificationStatus,
)
from app.domain.website_authorization import (
    WebsiteAuthorizationDeniedError,
    WebsiteAuthorizationGrant,
)
from app.services.commands import (
    ActorReference,
    CrawlEligibilityRequest,
)
from app.services.crawl_eligibility_service import (
    CrawlEligibilityDeniedError,
    CrawlEligibilityService,
)
from app.services.identity_service import (
    IdentityAccessDeniedError,
)
from app.services.website_access_service import (
    WebsiteAccessDeniedError,
)

pytestmark = pytest.mark.unit

NOW = datetime(2027, 1, 2, 9, 0, tzinfo=UTC)


@pytest.fixture
def request_data() -> CrawlEligibilityRequest:
    return CrawlEligibilityRequest(
        actor=ActorReference(uuid4()),
        scope=WebsiteScope(uuid4(), uuid4()),
        authorization_id=uuid4(),
        configuration_version=1,
        target_url="https://example.com/",
    )


@pytest.fixture
def settings() -> MagicMock:
    mock = MagicMock()
    mock.agent_execution_mode = "read_only"
    mock.respect_robots_txt = True
    mock.crawl_max_pages = 100
    mock.crawl_max_depth = 3
    mock.crawl_timeout_seconds = 30
    mock.crawl_requests_per_second = 1.0

    return mock


@pytest.fixture
def uow(
    request_data: CrawlEligibilityRequest,
) -> MagicMock:
    mock = MagicMock()
    mock.__enter__.return_value = mock
    mock.__exit__.return_value = False

    user_id = request_data.actor.user_id

    project_scope = ProjectScope(request_data.scope.project_id)

    mock.users.get_by_id.return_value = UserIdentity(
        user_id,
        "active",
    )

    mock.projects.get_by_scope.return_value = ProjectEntity(
        scope=project_scope,
        owner_user_id=user_id,
        project_name="Combined Service Test",
        description="Synthetic project",
        status=ProjectStatus.ACTIVE,
    )

    mock.memberships.get_for_user.return_value = ProjectMembership(
        membership_id=uuid4(),
        scope=project_scope,
        user_id=user_id,
        role=UserRole.SEO_ENGINEER,
        role_is_active=True,
        status="active",
        granted_at=NOW - timedelta(days=1),
        expires_at=NOW + timedelta(days=1),
    )

    mock.websites.get_by_scope.return_value = WebsiteEntity(
        scope=request_data.scope,
        website_name="Combined Test Website",
        base_url="https://example.com/",
        normalized_origin="https://example.com",
        environment=WebsiteEnvironment.DEVELOPMENT,
        status=WebsiteStatus.ACTIVE,
        verification_status=WebsiteVerificationStatus.VERIFIED,
    )

    mock.website_authorizations.get_by_id.return_value = WebsiteAuthorizationGrant(
        authorization_id=request_data.authorization_id,
        scope=request_data.scope,
        status="verified",
        authorized_origins=frozenset({"https://example.com"}),
        allowed_operations=frozenset({OperationType.READ}),
        evidence_reference="synthetic-test-evidence",
        created_at=NOW - timedelta(hours=2),
        verified_at=NOW - timedelta(hours=1),
        expires_at=NOW + timedelta(hours=1),
    )

    mock.website_configurations.get_by_version.return_value = WebsiteCrawlConfiguration(
        scope=request_data.scope,
        configuration_version=1,
        limits=CrawlLimits(
            max_pages=50,
            max_depth=2,
            request_timeout_seconds=15,
            requests_per_second=Decimal("0.5"),
        ),
        respect_robots_txt=True,
        allowed_resource_origins=frozenset({"https://example.com"}),
    )

    return mock


@pytest.fixture
def factory(uow: MagicMock) -> MagicMock:
    return MagicMock(return_value=uow)


@pytest.fixture
def verifier() -> MagicMock:
    return MagicMock(return_value=True)


@pytest.fixture
def service(
    factory: MagicMock,
    settings: MagicMock,
    verifier: MagicMock,
) -> CrawlEligibilityService:
    return CrawlEligibilityService(
        factory,
        settings,
        verifier,
        clock=lambda: NOW,
    )


def test_complete_eligible_crawl_flow(
    service: CrawlEligibilityService,
    request_data: CrawlEligibilityRequest,
    uow: MagicMock,
    factory: MagicMock,
) -> None:
    result = service.evaluate(request_data)

    assert result.policy_decision.allowed
    assert result.prerequisites.scope == request_data.scope
    assert result.prerequisites.role is UserRole.SEO_ENGINEER

    assert result.prerequisites.normalized_url == "https://example.com/"

    assert result.prerequisites.limits.max_pages == 50

    factory.assert_called_once_with()

    uow.users.get_by_id.assert_called_once()
    uow.projects.get_by_scope.assert_called_once()
    uow.memberships.get_for_user.assert_called_once()
    uow.websites.get_by_scope.assert_called_once()

    uow.website_authorizations.get_by_id.assert_called_once()
    uow.website_configurations.get_by_version.assert_called_once()

    uow.commit.assert_not_called()


def test_authentication_denial_stops_flow(
    service: CrawlEligibilityService,
    request_data: CrawlEligibilityRequest,
    verifier: MagicMock,
    factory: MagicMock,
) -> None:
    verifier.return_value = False

    with pytest.raises(CrawlEligibilityDeniedError):
        service.evaluate(request_data)

    factory.assert_not_called()


def test_inactive_user_stops_flow(
    service: CrawlEligibilityService,
    request_data: CrawlEligibilityRequest,
    uow: MagicMock,
) -> None:
    uow.users.get_by_id.return_value = UserIdentity(
        request_data.actor.user_id,
        "inactive",
    )

    with pytest.raises(IdentityAccessDeniedError):
        service.evaluate(request_data)

    uow.projects.get_by_scope.assert_not_called()


def test_expired_membership_stops_flow(
    service: CrawlEligibilityService,
    request_data: CrawlEligibilityRequest,
    uow: MagicMock,
) -> None:
    membership = uow.memberships.get_for_user.return_value

    uow.memberships.get_for_user.return_value = replace(
        membership,
        expires_at=NOW,
    )

    with pytest.raises(MembershipDeniedError):
        service.evaluate(request_data)

    uow.websites.get_by_scope.assert_not_called()


def test_wrong_website_scope_stops_flow(
    service: CrawlEligibilityService,
    request_data: CrawlEligibilityRequest,
    uow: MagicMock,
) -> None:
    website = uow.websites.get_by_scope.return_value

    uow.websites.get_by_scope.return_value = replace(
        website,
        scope=WebsiteScope(
            uuid4(),
            uuid4(),
        ),
    )

    with pytest.raises(WebsiteAccessDeniedError):
        service.evaluate(request_data)

    uow.website_authorizations.get_by_id.assert_not_called()


def test_revoked_authorization_stops_flow(
    service: CrawlEligibilityService,
    request_data: CrawlEligibilityRequest,
    uow: MagicMock,
) -> None:
    grant = uow.website_authorizations.get_by_id.return_value

    uow.website_authorizations.get_by_id.return_value = replace(
        grant,
        status="revoked",
        revoked_at=NOW,
    )

    with pytest.raises(WebsiteAuthorizationDeniedError):
        service.evaluate(request_data)

    uow.website_configurations.get_by_version.assert_not_called()


def test_missing_configuration_stops_flow(
    service: CrawlEligibilityService,
    request_data: CrawlEligibilityRequest,
    uow: MagicMock,
) -> None:
    uow.website_configurations.get_by_version.return_value = None

    with pytest.raises(InvalidCrawlConfigurationError):
        service.evaluate(request_data)

    uow.commit.assert_not_called()


def test_global_limit_override_stops_flow(
    service: CrawlEligibilityService,
    request_data: CrawlEligibilityRequest,
    uow: MagicMock,
) -> None:
    configuration = uow.website_configurations.get_by_version.return_value

    limits = replace(
        configuration.limits,
        max_pages=101,
    )

    uow.website_configurations.get_by_version.return_value = replace(
        configuration,
        limits=limits,
    )

    with pytest.raises(CrawlLimitExceededError):
        service.evaluate(request_data)

    uow.commit.assert_not_called()


def test_outside_origin_stops_flow(
    service: CrawlEligibilityService,
    request_data: CrawlEligibilityRequest,
    uow: MagicMock,
) -> None:
    request = replace(
        request_data,
        target_url="https://outside.example.com/",
    )

    with pytest.raises(WebsiteAuthorizationDeniedError):
        service.evaluate(request)

    uow.website_configurations.get_by_version.assert_not_called()
