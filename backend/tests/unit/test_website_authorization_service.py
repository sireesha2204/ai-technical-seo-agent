"""Website authorization application service tests."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock, patch
from uuid import uuid4

import pytest

from app.core.security.models import OperationType
from app.domain.scope import WebsiteScope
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
    InvalidServiceRequestError,
)
from app.services.project_access_service import (
    ProjectAccessDeniedError,
)
from app.services.results import (
    ProjectAccessResult,
    WebsiteLookupResult,
)
from app.services.website_authorization_service import (
    WebsiteAuthorizationService,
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
        target_url="https://example.com/page",
    )


@pytest.fixture
def grant(
    request_data: CrawlEligibilityRequest,
) -> WebsiteAuthorizationGrant:
    return WebsiteAuthorizationGrant(
        authorization_id=request_data.authorization_id,
        scope=request_data.scope,
        status="verified",
        authorized_origins=frozenset({"https://example.com"}),
        allowed_operations=frozenset({OperationType.READ}),
        evidence_reference="synthetic-evidence",
        created_at=NOW - timedelta(hours=2),
        verified_at=NOW - timedelta(hours=1),
        expires_at=NOW + timedelta(hours=1),
    )


@pytest.fixture
def uow(grant: WebsiteAuthorizationGrant) -> MagicMock:
    mock = MagicMock()
    mock.__enter__.return_value = mock
    mock.__exit__.return_value = False

    mock.website_authorizations.get_by_id.return_value = grant

    return mock


@pytest.fixture
def factory(uow: MagicMock) -> MagicMock:
    return MagicMock(return_value=uow)


@pytest.fixture
def website_lookup(
    request_data: CrawlEligibilityRequest,
) -> MagicMock:
    website = WebsiteEntity(
        scope=request_data.scope,
        website_name="Authorization Service Test",
        base_url="https://example.com/",
        normalized_origin="https://example.com",
        environment=WebsiteEnvironment.DEVELOPMENT,
        status=WebsiteStatus.ACTIVE,
        verification_status=WebsiteVerificationStatus.VERIFIED,
    )

    with patch("app.services.website_authorization_service.require_website_lookup") as mock:
        mock.return_value = WebsiteLookupResult(
            project_access=MagicMock(spec=ProjectAccessResult),
            website=website,
        )

        yield mock


def test_valid_website_authorization(
    request_data: CrawlEligibilityRequest,
    grant: WebsiteAuthorizationGrant,
    uow: MagicMock,
    factory: MagicMock,
    website_lookup: MagicMock,
) -> None:
    service = WebsiteAuthorizationService(
        factory,
        clock=lambda: NOW,
    )

    result = service.resolve(request_data)

    assert result.authorization == grant

    assert result.normalized_target_url == "https://example.com/page"

    uow.website_authorizations.get_by_id.assert_called_once_with(
        request_data.scope,
        request_data.authorization_id,
    )

    uow.commit.assert_not_called()


def test_missing_authorization_denied(
    request_data: CrawlEligibilityRequest,
    uow: MagicMock,
    factory: MagicMock,
    website_lookup: MagicMock,
) -> None:
    uow.website_authorizations.get_by_id.return_value = None

    service = WebsiteAuthorizationService(
        factory,
        clock=lambda: NOW,
    )

    with pytest.raises(WebsiteAuthorizationDeniedError):
        service.resolve(request_data)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("authorization_id", uuid4()),
        ("scope", WebsiteScope(uuid4(), uuid4())),
    ],
)
def test_authorization_mismatch_denied(
    field: str,
    value: object,
    request_data: CrawlEligibilityRequest,
    grant: WebsiteAuthorizationGrant,
    uow: MagicMock,
    factory: MagicMock,
    website_lookup: MagicMock,
) -> None:
    uow.website_authorizations.get_by_id.return_value = replace(
        grant,
        **{field: value},
    )

    service = WebsiteAuthorizationService(
        factory,
        clock=lambda: NOW,
    )

    with pytest.raises(WebsiteAuthorizationDeniedError):
        service.resolve(request_data)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("status", "pending"),
        ("expires_at", NOW),
        ("revoked_at", NOW),
        (
            "allowed_operations",
            frozenset({OperationType.ANALYZE}),
        ),
        (
            "authorized_origins",
            frozenset({"https://other.example.com"}),
        ),
    ],
)
def test_ineligible_authorization_denied(
    field: str,
    value: object,
    request_data: CrawlEligibilityRequest,
    grant: WebsiteAuthorizationGrant,
    uow: MagicMock,
    factory: MagicMock,
    website_lookup: MagicMock,
) -> None:
    uow.website_authorizations.get_by_id.return_value = replace(
        grant,
        **{field: value},
    )

    service = WebsiteAuthorizationService(
        factory,
        clock=lambda: NOW,
    )

    with pytest.raises(WebsiteAuthorizationDeniedError):
        service.resolve(request_data)


def test_outside_authorized_origin_denied(
    request_data: CrawlEligibilityRequest,
    factory: MagicMock,
    website_lookup: MagicMock,
) -> None:
    request = replace(
        request_data,
        target_url="https://outside.example.com/",
    )

    service = WebsiteAuthorizationService(
        factory,
        clock=lambda: NOW,
    )

    with pytest.raises(WebsiteAuthorizationDeniedError):
        service.resolve(request)


def test_project_denial_stops_authorization_lookup(
    request_data: CrawlEligibilityRequest,
    uow: MagicMock,
    factory: MagicMock,
    website_lookup: MagicMock,
) -> None:
    website_lookup.side_effect = ProjectAccessDeniedError()

    service = WebsiteAuthorizationService(
        factory,
        clock=lambda: NOW,
    )

    with pytest.raises(ProjectAccessDeniedError):
        service.resolve(request_data)

    uow.website_authorizations.get_by_id.assert_not_called()


def test_invalid_request_rejected(
    factory: MagicMock,
) -> None:
    service = WebsiteAuthorizationService(factory)

    with pytest.raises(InvalidServiceRequestError):
        service.resolve(None)

    factory.assert_not_called()
