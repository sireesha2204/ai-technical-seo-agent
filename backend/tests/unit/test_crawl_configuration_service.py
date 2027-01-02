"""Crawl configuration application service tests."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from unittest.mock import MagicMock, patch
from uuid import uuid4

import pytest

from app.core.security.models import OperationType
from app.domain.crawl_configuration import (
    CrawlLimitExceededError,
    CrawlLimits,
    CrawlOriginNotAuthorizedError,
    InvalidCrawlConfigurationError,
    WebsiteCrawlConfiguration,
)
from app.domain.scope import WebsiteScope
from app.domain.website_authorization import (
    WebsiteAuthorizationDeniedError,
    WebsiteAuthorizationGrant,
)
from app.services.commands import (
    ActorReference,
    CrawlEligibilityRequest,
    InvalidServiceRequestError,
)
from app.services.crawl_configuration_service import (
    CrawlConfigurationService,
    build_global_crawl_limits,
)

pytestmark = pytest.mark.unit

NOW = datetime(2027, 1, 2, 9, 0, tzinfo=UTC)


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
def request_data() -> CrawlEligibilityRequest:
    return CrawlEligibilityRequest(
        actor=ActorReference(uuid4()),
        scope=WebsiteScope(uuid4(), uuid4()),
        authorization_id=uuid4(),
        configuration_version=1,
        target_url="https://example.com/",
    )


@pytest.fixture
def configuration(
    request_data: CrawlEligibilityRequest,
) -> WebsiteCrawlConfiguration:
    return WebsiteCrawlConfiguration(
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


@pytest.fixture
def authorization(
    request_data: CrawlEligibilityRequest,
) -> MagicMock:
    grant = WebsiteAuthorizationGrant(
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

    with patch(
        "app.services.crawl_configuration_service.require_website_read_authorization"
    ) as mock:
        mock.return_value.authorization = grant

        yield mock


@pytest.fixture
def uow(
    configuration: WebsiteCrawlConfiguration,
) -> MagicMock:
    mock = MagicMock()
    mock.__enter__.return_value = mock
    mock.__exit__.return_value = False

    mock.website_configurations.get_by_version.return_value = configuration

    return mock


@pytest.fixture
def factory(uow: MagicMock) -> MagicMock:
    return MagicMock(return_value=uow)


def test_valid_configuration(
    request_data: CrawlEligibilityRequest,
    configuration: WebsiteCrawlConfiguration,
    settings: MagicMock,
    uow: MagicMock,
    factory: MagicMock,
    authorization: MagicMock,
) -> None:
    service = CrawlConfigurationService(
        factory,
        settings,
        clock=lambda: NOW,
    )

    result = service.resolve(request_data)

    assert result.configuration == configuration

    assert result.global_limits == CrawlLimits(
        max_pages=100,
        max_depth=3,
        request_timeout_seconds=30,
        requests_per_second=Decimal("1.0"),
    )

    authorization.assert_called_once_with(
        uow,
        request_data,
        NOW,
    )

    uow.website_configurations.get_by_version.assert_called_once_with(
        request_data.scope,
        request_data.configuration_version,
    )

    uow.commit.assert_not_called()


def test_disabled_robots_compliance_rejected(
    settings: MagicMock,
) -> None:
    settings.respect_robots_txt = False

    with pytest.raises(InvalidCrawlConfigurationError):
        build_global_crawl_limits(settings)


def test_non_read_only_settings_rejected(
    settings: MagicMock,
) -> None:
    settings.agent_execution_mode = "modify"

    with pytest.raises(InvalidCrawlConfigurationError):
        build_global_crawl_limits(settings)


def test_missing_configuration_rejected(
    request_data: CrawlEligibilityRequest,
    settings: MagicMock,
    uow: MagicMock,
    factory: MagicMock,
    authorization: MagicMock,
) -> None:
    uow.website_configurations.get_by_version.return_value = None

    service = CrawlConfigurationService(
        factory,
        settings,
        clock=lambda: NOW,
    )

    with pytest.raises(InvalidCrawlConfigurationError):
        service.resolve(request_data)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("scope", WebsiteScope(uuid4(), uuid4())),
        ("configuration_version", 2),
    ],
)
def test_configuration_mismatch_rejected(
    field: str,
    value: object,
    request_data: CrawlEligibilityRequest,
    configuration: WebsiteCrawlConfiguration,
    settings: MagicMock,
    uow: MagicMock,
    factory: MagicMock,
    authorization: MagicMock,
) -> None:
    uow.website_configurations.get_by_version.return_value = replace(
        configuration,
        **{field: value},
    )

    service = CrawlConfigurationService(
        factory,
        settings,
        clock=lambda: NOW,
    )

    with pytest.raises(InvalidCrawlConfigurationError):
        service.resolve(request_data)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("max_pages", 101),
        ("max_depth", 4),
        ("request_timeout_seconds", 31),
        ("requests_per_second", Decimal("1.1")),
    ],
)
def test_global_limit_override_rejected(
    field: str,
    value: object,
    request_data: CrawlEligibilityRequest,
    configuration: WebsiteCrawlConfiguration,
    settings: MagicMock,
    uow: MagicMock,
    factory: MagicMock,
    authorization: MagicMock,
) -> None:
    limits = replace(
        configuration.limits,
        **{field: value},
    )

    uow.website_configurations.get_by_version.return_value = replace(
        configuration,
        limits=limits,
    )

    service = CrawlConfigurationService(
        factory,
        settings,
        clock=lambda: NOW,
    )

    with pytest.raises(CrawlLimitExceededError):
        service.resolve(request_data)


def test_unauthorized_resource_origin_rejected(
    request_data: CrawlEligibilityRequest,
    configuration: WebsiteCrawlConfiguration,
    settings: MagicMock,
    uow: MagicMock,
    factory: MagicMock,
    authorization: MagicMock,
) -> None:
    uow.website_configurations.get_by_version.return_value = replace(
        configuration,
        allowed_resource_origins=frozenset({"https://outside.example.com"}),
    )

    service = CrawlConfigurationService(
        factory,
        settings,
        clock=lambda: NOW,
    )

    with pytest.raises(CrawlOriginNotAuthorizedError):
        service.resolve(request_data)


def test_authorization_denial_stops_configuration_lookup(
    request_data: CrawlEligibilityRequest,
    settings: MagicMock,
    uow: MagicMock,
    factory: MagicMock,
    authorization: MagicMock,
) -> None:
    authorization.side_effect = WebsiteAuthorizationDeniedError()

    service = CrawlConfigurationService(
        factory,
        settings,
        clock=lambda: NOW,
    )

    with pytest.raises(WebsiteAuthorizationDeniedError):
        service.resolve(request_data)

    uow.website_configurations.get_by_version.assert_not_called()


def test_invalid_request_rejected(
    settings: MagicMock,
    factory: MagicMock,
) -> None:
    service = CrawlConfigurationService(
        factory,
        settings,
    )

    with pytest.raises(InvalidServiceRequestError):
        service.resolve(None)

    factory.assert_not_called()
