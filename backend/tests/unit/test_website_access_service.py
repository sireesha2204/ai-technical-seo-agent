"""Website application access service tests."""

from dataclasses import replace
from datetime import UTC, datetime
from unittest.mock import MagicMock, patch
from uuid import uuid4

import pytest

from app.domain.scope import ProjectScope, WebsiteScope
from app.domain.website import (
    WebsiteEntity,
    WebsiteEnvironment,
    WebsiteStatus,
    WebsiteVerificationStatus,
)
from app.services.commands import (
    ActorReference,
    InvalidServiceRequestError,
    ProjectAccessRequest,
    WebsiteAccessRequest,
)
from app.services.project_access_service import (
    ProjectAccessDeniedError,
)
from app.services.results import ProjectAccessResult
from app.services.website_access_service import (
    WebsiteAccessDeniedError,
    WebsiteAccessService,
)

pytestmark = pytest.mark.unit

NOW = datetime(2027, 1, 2, 9, 0, tzinfo=UTC)


@pytest.fixture
def request_data() -> WebsiteAccessRequest:
    return WebsiteAccessRequest(
        actor=ActorReference(uuid4()),
        scope=WebsiteScope(uuid4(), uuid4()),
    )


@pytest.fixture
def website(
    request_data: WebsiteAccessRequest,
) -> WebsiteEntity:
    return WebsiteEntity(
        scope=request_data.scope,
        website_name="Website Access Test",
        base_url="https://example.com/",
        normalized_origin="https://example.com",
        environment=WebsiteEnvironment.DEVELOPMENT,
        status=WebsiteStatus.ACTIVE,
        verification_status=WebsiteVerificationStatus.VERIFIED,
    )


@pytest.fixture
def uow(website: WebsiteEntity) -> MagicMock:
    mock = MagicMock()
    mock.__enter__.return_value = mock
    mock.__exit__.return_value = False

    mock.websites.get_by_scope.return_value = website

    return mock


@pytest.fixture
def factory(uow: MagicMock) -> MagicMock:
    return MagicMock(return_value=uow)


@pytest.fixture
def project_access() -> MagicMock:
    with patch("app.services.website_access_service.require_project_access") as mock:
        mock.return_value = MagicMock(spec=ProjectAccessResult)
        yield mock


def test_scoped_website_retrieval(
    request_data: WebsiteAccessRequest,
    website: WebsiteEntity,
    uow: MagicMock,
    factory: MagicMock,
    project_access: MagicMock,
) -> None:
    clock = MagicMock(return_value=NOW)

    service = WebsiteAccessService(
        factory,
        clock=clock,
    )

    result = service.resolve(request_data)

    assert result.website == website

    assert result.project_access is project_access.return_value

    project_access.assert_called_once_with(
        uow,
        ProjectAccessRequest(
            request_data.actor,
            ProjectScope(request_data.scope.project_id),
        ),
        NOW,
    )

    uow.websites.get_by_scope.assert_called_once_with(request_data.scope)

    clock.assert_called_once_with()
    factory.assert_called_once_with()
    uow.commit.assert_not_called()
    uow.__exit__.assert_called_once()


def test_missing_website_denied(
    request_data: WebsiteAccessRequest,
    uow: MagicMock,
    factory: MagicMock,
    project_access: MagicMock,
) -> None:
    uow.websites.get_by_scope.return_value = None

    service = WebsiteAccessService(
        factory,
        clock=lambda: NOW,
    )

    with pytest.raises(WebsiteAccessDeniedError):
        service.resolve(request_data)


@pytest.mark.parametrize(
    "scope_field",
    ["project_id", "website_id"],
)
def test_website_scope_mismatch_denied(
    scope_field: str,
    request_data: WebsiteAccessRequest,
    website: WebsiteEntity,
    uow: MagicMock,
    factory: MagicMock,
    project_access: MagicMock,
) -> None:
    wrong_scope = replace(
        request_data.scope,
        **{scope_field: uuid4()},
    )

    uow.websites.get_by_scope.return_value = replace(
        website,
        scope=wrong_scope,
    )

    service = WebsiteAccessService(
        factory,
        clock=lambda: NOW,
    )

    with pytest.raises(WebsiteAccessDeniedError):
        service.resolve(request_data)


def test_project_denial_prevents_website_lookup(
    request_data: WebsiteAccessRequest,
    uow: MagicMock,
    factory: MagicMock,
    project_access: MagicMock,
) -> None:
    project_access.side_effect = ProjectAccessDeniedError()

    service = WebsiteAccessService(
        factory,
        clock=lambda: NOW,
    )

    with pytest.raises(ProjectAccessDeniedError):
        service.resolve(request_data)

    uow.websites.get_by_scope.assert_not_called()
    uow.commit.assert_not_called()


def test_pending_website_metadata_preserved(
    request_data: WebsiteAccessRequest,
    website: WebsiteEntity,
    uow: MagicMock,
    factory: MagicMock,
    project_access: MagicMock,
) -> None:
    uow.websites.get_by_scope.return_value = replace(
        website,
        status=WebsiteStatus.INACTIVE,
        verification_status=WebsiteVerificationStatus.PENDING,
    )

    service = WebsiteAccessService(
        factory,
        clock=lambda: NOW,
    )

    result = service.resolve(request_data)

    assert result.website.status is WebsiteStatus.INACTIVE

    assert result.website.verification_status is WebsiteVerificationStatus.PENDING


def test_invalid_request_rejected_before_transaction(
    factory: MagicMock,
) -> None:
    service = WebsiteAccessService(factory)

    with pytest.raises(InvalidServiceRequestError):
        service.resolve(None)

    factory.assert_not_called()


def test_website_repository_failure_propagates(
    request_data: WebsiteAccessRequest,
    uow: MagicMock,
    factory: MagicMock,
    project_access: MagicMock,
) -> None:
    error = RuntimeError("Synthetic website repository failure")

    uow.websites.get_by_scope.side_effect = error

    service = WebsiteAccessService(
        factory,
        clock=lambda: NOW,
    )

    with pytest.raises(RuntimeError) as result:
        service.resolve(request_data)

    assert result.value is error

    uow.__exit__.assert_called_once()
    uow.commit.assert_not_called()
