"""Verify crawl configuration and policy restrictions."""

from dataclasses import replace
from datetime import UTC, datetime
from decimal import Decimal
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
from app.domain.exceptions import ScopeMismatchError
from app.domain.scope import WebsiteScope
from app.domain.website_authorization import WebsiteAuthorizationGrant

pytestmark = pytest.mark.unit


@pytest.fixture
def limits() -> CrawlLimits:
    return CrawlLimits(
        max_pages=100,
        max_depth=5,
        request_timeout_seconds=10,
        requests_per_second=Decimal("2"),
    )


@pytest.fixture
def configuration(
    limits: CrawlLimits,
) -> WebsiteCrawlConfiguration:
    return WebsiteCrawlConfiguration(
        scope=WebsiteScope(uuid4(), uuid4()),
        configuration_version=1,
        limits=limits,
        respect_robots_txt=True,
        allowed_resource_origins=frozenset({"https://example.com"}),
    )


@pytest.fixture
def authorization(
    configuration: WebsiteCrawlConfiguration,
) -> WebsiteAuthorizationGrant:
    now = datetime.now(UTC)

    return WebsiteAuthorizationGrant(
        authorization_id=uuid4(),
        scope=configuration.scope,
        status="verified",
        authorized_origins=frozenset({"https://example.com"}),
        allowed_operations=frozenset({OperationType.READ}),
        evidence_reference="synthetic-evidence",
        created_at=now,
        verified_at=now,
    )


def test_valid_configuration(
    configuration: WebsiteCrawlConfiguration,
    authorization: WebsiteAuthorizationGrant,
    limits: CrawlLimits,
) -> None:
    configuration.require_within_policy(
        limits,
        authorization,
    )


@pytest.mark.parametrize(
    "changes",
    [
        {"max_pages": 0},
        {"max_pages": True},
        {"max_depth": -1},
        {"request_timeout_seconds": 0},
        {"requests_per_second": Decimal("0")},
        {"requests_per_second": Decimal("NaN")},
        {"requests_per_second": Decimal("Infinity")},
    ],
)
def test_invalid_crawl_limits(
    limits: CrawlLimits,
    changes: dict,
) -> None:
    with pytest.raises(InvalidCrawlConfigurationError):
        replace(limits, **changes)


@pytest.mark.parametrize(
    "changes",
    [
        {"max_pages": 101},
        {"max_depth": 6},
        {"request_timeout_seconds": 11},
        {"requests_per_second": Decimal("2.1")},
    ],
)
def test_global_limit_exceeded(
    limits: CrawlLimits,
    changes: dict,
) -> None:
    proposed = replace(limits, **changes)

    with pytest.raises(CrawlLimitExceededError):
        proposed.require_within(limits)


def test_robots_compliance_required(
    configuration: WebsiteCrawlConfiguration,
) -> None:
    with pytest.raises(InvalidCrawlConfigurationError):
        replace(
            configuration,
            respect_robots_txt=False,
        )


def test_invalid_configuration_version(
    configuration: WebsiteCrawlConfiguration,
) -> None:
    with pytest.raises(InvalidCrawlConfigurationError):
        replace(
            configuration,
            configuration_version=0,
        )


def test_unauthorized_resource_origin(
    configuration: WebsiteCrawlConfiguration,
    authorization: WebsiteAuthorizationGrant,
    limits: CrawlLimits,
) -> None:
    modified = replace(
        configuration,
        allowed_resource_origins=frozenset({"https://other-example.com"}),
    )

    with pytest.raises(CrawlOriginNotAuthorizedError):
        modified.require_within_policy(
            limits,
            authorization,
        )


def test_configuration_scope_mismatch(
    configuration: WebsiteCrawlConfiguration,
    authorization: WebsiteAuthorizationGrant,
    limits: CrawlLimits,
) -> None:
    modified = replace(
        authorization,
        scope=WebsiteScope(uuid4(), uuid4()),
    )

    with pytest.raises(ScopeMismatchError):
        configuration.require_within_policy(
            limits,
            modified,
        )


def test_noncanonical_resource_origin(
    configuration: WebsiteCrawlConfiguration,
) -> None:
    with pytest.raises(InvalidCrawlConfigurationError):
        replace(
            configuration,
            allowed_resource_origins=frozenset({"https://example.com/page"}),
        )
