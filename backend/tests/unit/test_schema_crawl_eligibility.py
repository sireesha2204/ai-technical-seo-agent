"""Verify crawl eligibility API contracts."""

from decimal import Decimal
from uuid import UUID, uuid4

import pytest
from pydantic import ValidationError

from app.schemas.crawl_eligibility import (
    CrawlEligibilityBody,
    CrawlEligibilityResponse,
)

pytestmark = pytest.mark.unit


def request_data() -> dict[str, object]:
    return {
        "authorization_id": uuid4(),
        "configuration_version": 1,
        "target_url": "https://example.com/services/",
    }


def response_data() -> dict[str, object]:
    return {
        "project_id": uuid4(),
        "website_id": uuid4(),
        "authorization_id": uuid4(),
        "configuration_version": 1,
        "status": "eligible",
        "operation": "read",
        "execution_mode": "read_only",
        "limits": {
            "crawl_max_pages": 100,
            "crawl_max_depth": 3,
            "request_timeout_seconds": 30,
            "requests_per_second": Decimal("0.5"),
        },
    }


def test_valid_crawl_request() -> None:
    result = CrawlEligibilityBody.model_validate(request_data())

    assert result.configuration_version == 1
    assert result.target_url == "https://example.com/services/"


def test_target_url_with_query() -> None:
    data = request_data()
    data["target_url"] = "https://example.com/search?q=seo"

    result = CrawlEligibilityBody.model_validate(data)

    assert result.target_url == data["target_url"]


@pytest.mark.parametrize(
    "identifier",
    [UUID(int=0), "invalid", None],
)
def test_invalid_authorization_identifier(identifier: object) -> None:
    data = request_data()
    data["authorization_id"] = identifier

    with pytest.raises(ValidationError):
        CrawlEligibilityBody.model_validate(data)


@pytest.mark.parametrize(
    "version",
    [0, -1, True, "1"],
)
def test_invalid_configuration_version(version: object) -> None:
    data = request_data()
    data["configuration_version"] = version

    with pytest.raises(ValidationError):
        CrawlEligibilityBody.model_validate(data)


@pytest.mark.parametrize(
    "url",
    [
        "",
        "ftp://example.com/",
        "http://localhost/",
        "http://127.0.0.1/",
        "https://user:password@example.com/",
    ],
)
def test_invalid_target_url(url: str) -> None:
    data = request_data()
    data["target_url"] = url

    with pytest.raises(ValidationError):
        CrawlEligibilityBody.model_validate(data)


@pytest.mark.parametrize(
    "field",
    [
        "project_id",
        "website_id",
        "actor_user_id",
        "role",
        "authenticated",
        "website_authorized",
    ],
)
def test_untrusted_request_fields(field: str) -> None:
    data = request_data()
    data[field] = True

    with pytest.raises(ValidationError):
        CrawlEligibilityBody.model_validate(data)


def test_valid_eligibility_response() -> None:
    result = CrawlEligibilityResponse.model_validate(response_data())

    assert result.status == "eligible"
    assert result.operation == "read"
    assert result.limits.crawl_max_pages == 100
    assert result.limits.requests_per_second == Decimal("0.5")


@pytest.mark.parametrize(
    "status",
    ["denied", "unknown"],
)
def test_invalid_success_status(status: str) -> None:
    data = response_data()
    data["status"] = status

    with pytest.raises(ValidationError):
        CrawlEligibilityResponse.model_validate(data)


@pytest.mark.parametrize(
    "operation",
    ["modify", "recover"],
)
def test_unsupported_operation(operation: str) -> None:
    data = response_data()
    data["operation"] = operation

    with pytest.raises(ValidationError):
        CrawlEligibilityResponse.model_validate(data)


def test_unsupported_execution_mode() -> None:
    data = response_data()
    data["execution_mode"] = "autonomous_modify"

    with pytest.raises(ValidationError):
        CrawlEligibilityResponse.model_validate(data)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("crawl_max_pages", 1001),
        ("crawl_max_depth", -1),
        ("requests_per_second", Decimal("2")),
    ],
)
def test_invalid_effective_limits(field: str, value: object) -> None:
    data = response_data()

    data["limits"] = {
        "crawl_max_pages": 100,
        "crawl_max_depth": 3,
        "request_timeout_seconds": 30,
        "requests_per_second": Decimal("0.5"),
        field: value,
    }

    with pytest.raises(ValidationError):
        CrawlEligibilityResponse.model_validate(data)


@pytest.mark.parametrize(
    "field",
    [
        "internal_policy_result",
        "access_token",
        "authorization_grant",
    ],
)
def test_internal_response_fields(field: str) -> None:
    data = response_data()
    data[field] = "synthetic-value"

    with pytest.raises(ValidationError):
        CrawlEligibilityResponse.model_validate(data)
