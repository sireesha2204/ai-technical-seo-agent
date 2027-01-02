"""Verify website API schema validation."""

from uuid import UUID, uuid4

import pytest
from pydantic import ValidationError

from app.schemas.website import (
    WebsitePath,
    WebsiteRegistrationRequest,
    WebsiteResponse,
)

pytestmark = pytest.mark.unit


def registration_data() -> dict[str, object]:
    return {
        "website_name": "Example Website",
        "base_url": "https://example.com/",
        "environment": "DEVELOPMENT",
    }


def response_data() -> dict[str, object]:
    return {
        **registration_data(),
        "project_id": uuid4(),
        "website_id": uuid4(),
        "normalized_origin": "https://example.com",
        "status": "active",
        "verification_status": "pending",
    }


def test_valid_website_path() -> None:
    project_id = uuid4()
    website_id = uuid4()

    result = WebsitePath(
        project_id=project_id,
        website_id=website_id,
    )

    assert result.project_id == project_id
    assert result.website_id == website_id


@pytest.mark.parametrize(
    "field",
    ["project_id", "website_id"],
)
def test_zero_scope_identifier(field: str) -> None:
    data = {
        "project_id": uuid4(),
        "website_id": uuid4(),
    }

    data[field] = UUID(int=0)

    with pytest.raises(ValidationError):
        WebsitePath.model_validate(data)


def test_valid_registration() -> None:
    result = WebsiteRegistrationRequest.model_validate(registration_data())

    assert result.website_name == "Example Website"
    assert result.base_url == "https://example.com/"


@pytest.mark.parametrize(
    "name",
    ["", "   ", "a" * 151],
)
def test_invalid_website_name(name: str) -> None:
    data = registration_data()
    data["website_name"] = name

    with pytest.raises(ValidationError):
        WebsiteRegistrationRequest.model_validate(data)


@pytest.mark.parametrize(
    "url",
    [
        "ftp://example.com/",
        "http://localhost/",
        "http://127.0.0.1/",
        "https://user:password@example.com/",
        "https://example.com/?query=value",
        "https://example.com/#section",
        "https://example.com/" + "a" * 2048,
        "https://example.com:8443/",
        "https://example.com/" + "\u00e9" * 1020,
    ],
)
def test_invalid_base_url(url: str) -> None:
    data = registration_data()
    data["base_url"] = url

    with pytest.raises(ValidationError):
        WebsiteRegistrationRequest.model_validate(data)


@pytest.mark.parametrize(
    "field",
    [
        "project_id",
        "verification_status",
        "created_by",
        "status",
    ],
)
def test_unexpected_registration_field(field: str) -> None:
    data = registration_data()
    data[field] = "synthetic-value"

    with pytest.raises(ValidationError):
        WebsiteRegistrationRequest.model_validate(data)


def test_invalid_environment() -> None:
    data = registration_data()
    data["environment"] = "UNKNOWN"

    with pytest.raises(ValidationError):
        WebsiteRegistrationRequest.model_validate(data)


def test_valid_website_response() -> None:
    result = WebsiteResponse.model_validate(response_data())

    assert result.normalized_origin == "https://example.com"
    assert result.verification_status == "pending"


def test_mismatched_website_origin() -> None:
    data = response_data()
    data["normalized_origin"] = "https://other.example.com"

    with pytest.raises(ValidationError):
        WebsiteResponse.model_validate(data)


def test_invalid_website_status() -> None:
    data = response_data()
    data["status"] = "unknown"

    with pytest.raises(ValidationError):
        WebsiteResponse.model_validate(data)


def test_invalid_verification_status() -> None:
    data = response_data()
    data["verification_status"] = "unknown"

    with pytest.raises(ValidationError):
        WebsiteResponse.model_validate(data)
