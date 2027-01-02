"""Verify crawl configuration API schemas."""

from decimal import Decimal
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.schemas.crawl_configuration import (
    CrawlConfigurationResponse,
    WebsiteConfigurationPath,
)

pytestmark = pytest.mark.unit


def path_data() -> dict[str, object]:
    return {
        "project_id": uuid4(),
        "website_id": uuid4(),
        "configuration_version": 1,
    }


def response_data() -> dict[str, object]:
    return {
        **path_data(),
        "crawl_max_pages": 100,
        "crawl_max_depth": 3,
        "request_timeout_seconds": 30,
        "requests_per_second": Decimal("0.5"),
        "respect_robots_txt": True,
        "allowed_resource_origins": ("https://example.com",),
        "execution_mode": "read_only",
    }


def test_valid_configuration_path() -> None:
    result = WebsiteConfigurationPath.model_validate(path_data())

    assert result.configuration_version == 1


@pytest.mark.parametrize(
    "version",
    [0, -1, True, "1"],
)
def test_invalid_configuration_version(version: object) -> None:
    data = path_data()
    data["configuration_version"] = version

    with pytest.raises(ValidationError):
        WebsiteConfigurationPath.model_validate(data)


def test_configuration_path_rejects_override() -> None:
    data = path_data()
    data["crawl_max_pages"] = 1000

    with pytest.raises(ValidationError):
        WebsiteConfigurationPath.model_validate(data)


def test_valid_configuration_response() -> None:
    result = CrawlConfigurationResponse.model_validate(response_data())

    assert result.crawl_max_pages == 100
    assert result.requests_per_second == Decimal("0.5")
    assert result.respect_robots_txt is True

    assert result.model_dump(mode="json")["requests_per_second"] == "0.5"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("crawl_max_pages", 0),
        ("crawl_max_pages", 1001),
        ("crawl_max_pages", True),
        ("crawl_max_depth", -1),
        ("crawl_max_depth", 11),
        ("request_timeout_seconds", 0),
        ("request_timeout_seconds", 121),
        ("requests_per_second", Decimal("0")),
        ("requests_per_second", Decimal("1.01")),
        ("requests_per_second", Decimal("NaN")),
        ("requests_per_second", Decimal("Infinity")),
        ("requests_per_second", "0.5"),
    ],
)
def test_invalid_crawl_limits(field: str, value: object) -> None:
    data = response_data()
    data[field] = value

    with pytest.raises(ValidationError):
        CrawlConfigurationResponse.model_validate(data)


@pytest.mark.parametrize(
    "value",
    [False, 1, "true"],
)
def test_robots_txt_required(value: object) -> None:
    data = response_data()
    data["respect_robots_txt"] = value

    with pytest.raises(ValidationError):
        CrawlConfigurationResponse.model_validate(data)


def test_modification_mode_rejected() -> None:
    data = response_data()
    data["execution_mode"] = "modify"

    with pytest.raises(ValidationError):
        CrawlConfigurationResponse.model_validate(data)


@pytest.mark.parametrize(
    "origins",
    [
        ("https://example.com/path",),
        ("http://localhost",),
        ("https://EXAMPLE.COM",),
        ("https://example.com", "https://example.com"),
    ],
)
def test_invalid_resource_origins(origins: tuple[str, ...]) -> None:
    data = response_data()
    data["allowed_resource_origins"] = origins

    with pytest.raises(ValidationError):
        CrawlConfigurationResponse.model_validate(data)


@pytest.mark.parametrize(
    "field",
    ["configuration_data", "policy_override"],
)
def test_internal_configuration_fields_rejected(field: str) -> None:
    data = response_data()
    data[field] = {}

    with pytest.raises(ValidationError):
        CrawlConfigurationResponse.model_validate(data)
