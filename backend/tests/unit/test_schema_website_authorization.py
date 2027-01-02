"""Verify website authorization schema contracts."""

from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest
from pydantic import ValidationError

from app.schemas.website_authorization import (
    WebsiteAuthorizationPath,
    WebsiteReadAuthorizationResponse,
)

pytestmark = pytest.mark.unit

NOW = datetime(2027, 1, 2, 9, tzinfo=UTC)


def path_data() -> dict[str, object]:
    return {
        "project_id": uuid4(),
        "website_id": uuid4(),
        "authorization_id": uuid4(),
    }


def response_data() -> dict[str, object]:
    return {
        **path_data(),
        "authorization_status": "verified",
        "operation": "read",
        "verified_at": NOW,
        "expires_at": NOW + timedelta(days=1),
    }


def test_valid_authorization_path() -> None:
    data = path_data()

    result = WebsiteAuthorizationPath.model_validate(data)

    assert result.authorization_id == data["authorization_id"]


@pytest.mark.parametrize(
    "field",
    ["project_id", "website_id", "authorization_id"],
)
def test_invalid_scope_identifier(field: str) -> None:
    data = path_data()
    data[field] = UUID(int=0)

    with pytest.raises(ValidationError):
        WebsiteAuthorizationPath.model_validate(data)


@pytest.mark.parametrize(
    "field",
    [
        "actor_user_id",
        "role",
        "authenticated",
        "authorization_status",
    ],
)
def test_untrusted_authorization_fields(field: str) -> None:
    data = path_data()
    data[field] = True

    with pytest.raises(ValidationError):
        WebsiteAuthorizationPath.model_validate(data)


def test_valid_authorization_response() -> None:
    result = WebsiteReadAuthorizationResponse.model_validate(response_data())

    assert result.authorization_status == "verified"
    assert result.operation == "read"
    assert result.verified_at == NOW


def test_authorization_without_expiration() -> None:
    data = response_data()
    data["expires_at"] = None

    result = WebsiteReadAuthorizationResponse.model_validate(data)

    assert result.expires_at is None


@pytest.mark.parametrize(
    "status",
    ["pending", "failed", "revoked"],
)
def test_nonverified_authorization_status(status: str) -> None:
    data = response_data()
    data["authorization_status"] = status

    with pytest.raises(ValidationError):
        WebsiteReadAuthorizationResponse.model_validate(data)


@pytest.mark.parametrize(
    "operation",
    ["modify", "recover", "analyze"],
)
def test_unsupported_operation(operation: str) -> None:
    data = response_data()
    data["operation"] = operation

    with pytest.raises(ValidationError):
        WebsiteReadAuthorizationResponse.model_validate(data)


@pytest.mark.parametrize(
    "field",
    ["verified_at", "expires_at"],
)
def test_timezone_required(field: str) -> None:
    data = response_data()
    data[field] = datetime(2027, 1, 2, 9)

    with pytest.raises(ValidationError):
        WebsiteReadAuthorizationResponse.model_validate(data)


@pytest.mark.parametrize(
    "expiration",
    [NOW, NOW - timedelta(seconds=1)],
)
def test_invalid_expiration(expiration: datetime) -> None:
    data = response_data()
    data["expires_at"] = expiration

    with pytest.raises(ValidationError):
        WebsiteReadAuthorizationResponse.model_validate(data)


@pytest.mark.parametrize(
    "field",
    [
        "evidence_reference",
        "verification_token",
        "internal_policy_result",
    ],
)
def test_internal_fields_rejected(field: str) -> None:
    data = response_data()
    data[field] = "synthetic-value"

    with pytest.raises(ValidationError):
        WebsiteReadAuthorizationResponse.model_validate(data)
