"""Verify explicit website authorization eligibility."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from app.core.security.models import OperationType
from app.domain.exceptions import ScopeMismatchError
from app.domain.scope import WebsiteScope
from app.domain.website import (
    WebsiteEntity,
    WebsiteEnvironment,
    WebsiteNotActiveError,
    WebsiteStatus,
)
from app.domain.website_authorization import (
    InvalidAuthorizationError,
    WebsiteAuthorizationDeniedError,
    WebsiteAuthorizationGrant,
)

pytestmark = pytest.mark.unit

NOW = datetime(2026, 12, 31, 10, 0, tzinfo=UTC)


@pytest.fixture
def website() -> WebsiteEntity:
    registered = WebsiteEntity.create_registration(
        scope=WebsiteScope(uuid4(), uuid4()),
        website_name="Example Website",
        base_url="https://example.com",
        environment=WebsiteEnvironment.DEVELOPMENT,
    )

    return replace(
        registered,
        status=WebsiteStatus.ACTIVE,
    )


@pytest.fixture
def authorization(
    website: WebsiteEntity,
) -> WebsiteAuthorizationGrant:
    return WebsiteAuthorizationGrant(
        authorization_id=uuid4(),
        scope=website.scope,
        status="verified",
        authorized_origins=frozenset({"https://example.com"}),
        allowed_operations=frozenset({OperationType.READ}),
        evidence_reference="synthetic-evidence",
        created_at=NOW - timedelta(days=2),
        verified_at=NOW - timedelta(days=1),
        expires_at=NOW + timedelta(days=1),
    )


def test_authorized_read(
    website: WebsiteEntity,
    authorization: WebsiteAuthorizationGrant,
) -> None:
    assert (
        authorization.require_operation(
            website,
            OperationType.READ,
            "https://example.com/about",
            NOW,
        )
        == "https://example.com/about"
    )


@pytest.mark.parametrize(
    "changes",
    [
        {"status": "pending"},
        {"status": "failed"},
        {"status": "revoked"},
        {"status": "unknown"},
        {"verified_at": None},
        {"verified_at": NOW + timedelta(hours=1)},
        {"expires_at": NOW},
        {"revoked_at": NOW},
        {"allowed_operations": frozenset()},
    ],
)
def test_invalid_authorization_denied(
    website: WebsiteEntity,
    authorization: WebsiteAuthorizationGrant,
    changes: dict,
) -> None:
    modified = replace(authorization, **changes)

    with pytest.raises(WebsiteAuthorizationDeniedError):
        modified.require_operation(
            website,
            OperationType.READ,
            "https://example.com/",
            NOW,
        )


def test_cross_website_authorization_rejected(
    website: WebsiteEntity,
    authorization: WebsiteAuthorizationGrant,
) -> None:
    modified = replace(
        authorization,
        scope=WebsiteScope(uuid4(), uuid4()),
    )

    with pytest.raises(ScopeMismatchError):
        modified.require_operation(
            website,
            OperationType.READ,
            website.base_url,
            NOW,
        )


def test_unauthorized_operation_rejected(
    website: WebsiteEntity,
    authorization: WebsiteAuthorizationGrant,
) -> None:
    with pytest.raises(WebsiteAuthorizationDeniedError):
        authorization.require_operation(
            website,
            OperationType.MODIFY,
            website.base_url,
            NOW,
        )


@pytest.mark.parametrize(
    "url",
    [
        "https://other-example.com/",
        "http://127.0.0.1/",
    ],
)
def test_unauthorized_target_rejected(
    website: WebsiteEntity,
    authorization: WebsiteAuthorizationGrant,
    url: str,
) -> None:
    with pytest.raises(WebsiteAuthorizationDeniedError):
        authorization.require_operation(
            website,
            OperationType.READ,
            url,
            NOW,
        )


def test_missing_base_origin_rejected(
    website: WebsiteEntity,
    authorization: WebsiteAuthorizationGrant,
) -> None:
    modified = replace(
        authorization,
        authorized_origins=frozenset({"https://other-example.com"}),
    )

    with pytest.raises(WebsiteAuthorizationDeniedError):
        modified.require_operation(
            website,
            OperationType.READ,
            "https://other-example.com/",
            NOW,
        )


def test_noncanonical_origin_rejected(
    authorization: WebsiteAuthorizationGrant,
) -> None:
    with pytest.raises(InvalidAuthorizationError):
        replace(
            authorization,
            authorized_origins=frozenset({"https://example.com/about"}),
        )


def test_inactive_website_rejected(
    website: WebsiteEntity,
    authorization: WebsiteAuthorizationGrant,
) -> None:
    inactive = replace(
        website,
        status=WebsiteStatus.INACTIVE,
    )

    with pytest.raises(WebsiteNotActiveError):
        authorization.require_operation(
            inactive,
            OperationType.READ,
            inactive.base_url,
            NOW,
        )


def test_no_expiration_grant(
    website: WebsiteEntity,
    authorization: WebsiteAuthorizationGrant,
) -> None:
    modified = replace(
        authorization,
        expires_at=None,
    )

    assert (
        modified.require_operation(
            website,
            OperationType.READ,
            website.base_url,
            NOW,
        )
        == website.base_url
    )
