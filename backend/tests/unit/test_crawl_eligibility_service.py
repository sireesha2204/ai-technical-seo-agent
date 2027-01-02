"""Crawl eligibility application service tests."""

from datetime import UTC, datetime
from decimal import Decimal
from unittest.mock import MagicMock, patch
from uuid import uuid4

import pytest

from app.core.security.models import (
    OperationType,
    PolicyDecision,
    PolicyOutcome,
    RiskLevel,
    UserRole,
)
from app.domain.crawl_configuration import CrawlLimits
from app.domain.crawl_prerequisites import CrawlPrerequisiteResult
from app.domain.scope import WebsiteScope
from app.domain.website_authorization import (
    WebsiteAuthorizationDeniedError,
)
from app.services.commands import (
    ActorReference,
    CrawlEligibilityRequest,
    InvalidServiceRequestError,
)
from app.services.crawl_eligibility_service import (
    CrawlEligibilityDeniedError,
    CrawlEligibilityService,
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
def uow() -> MagicMock:
    mock = MagicMock()
    mock.__enter__.return_value = mock
    mock.__exit__.return_value = False

    return mock


@pytest.fixture
def factory(uow: MagicMock) -> MagicMock:
    return MagicMock(return_value=uow)


@pytest.fixture
def verifier() -> MagicMock:
    return MagicMock(return_value=True)


@pytest.fixture
def configuration_loader() -> MagicMock:
    with patch("app.services.crawl_eligibility_service.require_crawl_configuration") as mock:
        yield mock


@pytest.fixture
def prerequisite_validator(
    request_data: CrawlEligibilityRequest,
) -> MagicMock:
    with patch("app.services.crawl_eligibility_service.CrawlPrerequisites") as mock:
        mock.return_value.validate.return_value = CrawlPrerequisiteResult(
            scope=request_data.scope,
            role=UserRole.SEO_ENGINEER,
            normalized_url="https://example.com/",
            limits=CrawlLimits(
                max_pages=50,
                max_depth=2,
                request_timeout_seconds=15,
                requests_per_second=Decimal("0.5"),
            ),
        )

        yield mock


def test_eligible_crawl(
    request_data: CrawlEligibilityRequest,
    settings: MagicMock,
    uow: MagicMock,
    factory: MagicMock,
    verifier: MagicMock,
    configuration_loader: MagicMock,
    prerequisite_validator: MagicMock,
) -> None:
    service = CrawlEligibilityService(
        factory,
        settings,
        verifier,
        clock=lambda: NOW,
    )

    result = service.evaluate(request_data)

    assert result.policy_decision.allowed
    assert result.prerequisites.scope == request_data.scope

    verifier.assert_called_once_with(request_data.actor)

    prerequisite_validator.return_value.validate.assert_called_once_with(
        request_data.target_url,
        NOW,
    )

    factory.assert_called_once_with()
    uow.commit.assert_not_called()


@pytest.mark.parametrize(
    "authentication_result",
    [False, None, 1],
)
def test_unverified_actor_denied(
    authentication_result: object,
    request_data: CrawlEligibilityRequest,
    settings: MagicMock,
    factory: MagicMock,
    verifier: MagicMock,
) -> None:
    verifier.return_value = authentication_result

    service = CrawlEligibilityService(
        factory,
        settings,
        verifier,
    )

    with pytest.raises(CrawlEligibilityDeniedError):
        service.evaluate(request_data)

    factory.assert_not_called()


def test_invalid_request_rejected(
    settings: MagicMock,
    factory: MagicMock,
    verifier: MagicMock,
) -> None:
    service = CrawlEligibilityService(
        factory,
        settings,
        verifier,
    )

    with pytest.raises(InvalidServiceRequestError):
        service.evaluate(None)

    factory.assert_not_called()
    verifier.assert_not_called()


def test_authorization_denial_prevents_evaluation(
    request_data: CrawlEligibilityRequest,
    settings: MagicMock,
    factory: MagicMock,
    verifier: MagicMock,
    configuration_loader: MagicMock,
    prerequisite_validator: MagicMock,
) -> None:
    configuration_loader.side_effect = WebsiteAuthorizationDeniedError()

    service = CrawlEligibilityService(
        factory,
        settings,
        verifier,
        clock=lambda: NOW,
    )

    with pytest.raises(WebsiteAuthorizationDeniedError):
        service.evaluate(request_data)

    prerequisite_validator.assert_not_called()


def test_policy_denial_prevents_eligibility(
    request_data: CrawlEligibilityRequest,
    settings: MagicMock,
    factory: MagicMock,
    verifier: MagicMock,
    configuration_loader: MagicMock,
    prerequisite_validator: MagicMock,
) -> None:
    service = CrawlEligibilityService(
        factory,
        settings,
        verifier,
        clock=lambda: NOW,
    )

    with patch("app.services.crawl_eligibility_service.PolicyEngine.evaluate") as evaluate:
        evaluate.return_value = PolicyDecision(
            outcome=PolicyOutcome.DENY,
            code="TEST_DENIAL",
            reason="Synthetic policy denial.",
        )

        with pytest.raises(CrawlEligibilityDeniedError):
            service.evaluate(request_data)

        policy_context = evaluate.call_args.args[0]

        assert policy_context.role is UserRole.SEO_ENGINEER
        assert policy_context.operation is OperationType.READ
        assert policy_context.risk is RiskLevel.R0
        assert policy_context.authenticated is True
        assert policy_context.project_access is True
        assert policy_context.website_authorized is True


def test_prerequisite_scope_mismatch_denied(
    request_data: CrawlEligibilityRequest,
    settings: MagicMock,
    factory: MagicMock,
    verifier: MagicMock,
    configuration_loader: MagicMock,
    prerequisite_validator: MagicMock,
) -> None:
    prerequisite_validator.return_value.validate.return_value = CrawlPrerequisiteResult(
        scope=WebsiteScope(uuid4(), uuid4()),
        role=UserRole.SEO_ENGINEER,
        normalized_url="https://example.com/",
        limits=CrawlLimits(
            max_pages=10,
            max_depth=1,
            request_timeout_seconds=10,
            requests_per_second=Decimal("0.5"),
        ),
    )

    service = CrawlEligibilityService(
        factory,
        settings,
        verifier,
        clock=lambda: NOW,
    )

    with pytest.raises(CrawlEligibilityDeniedError):
        service.evaluate(request_data)


def test_authentication_verifier_failure(
    request_data: CrawlEligibilityRequest,
    settings: MagicMock,
    factory: MagicMock,
    verifier: MagicMock,
) -> None:
    error = RuntimeError("Synthetic authentication verifier failure")

    verifier.side_effect = error

    service = CrawlEligibilityService(
        factory,
        settings,
        verifier,
    )

    with pytest.raises(RuntimeError) as result:
        service.evaluate(request_data)

    assert result.value is error
    factory.assert_not_called()
