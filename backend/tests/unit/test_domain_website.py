"""Verify website registration and domain lifecycle rules."""

from dataclasses import replace
from uuid import uuid4

import pytest

from app.domain.scope import WebsiteScope
from app.domain.website import (
    InvalidWebsiteError,
    WebsiteEntity,
    WebsiteEnvironment,
    WebsiteNotActiveError,
    WebsiteStatus,
    WebsiteVerificationStatus,
)

pytestmark = pytest.mark.unit


def register_website(
    url: str = "https://example.com",
    name: str = "Example Website",
) -> WebsiteEntity:
    return WebsiteEntity.create_registration(
        scope=WebsiteScope(uuid4(), uuid4()),
        website_name=name,
        base_url=url,
        environment=WebsiteEnvironment.DEVELOPMENT,
    )


def test_registration_defaults() -> None:
    website = register_website(url="https://EXAMPLE.com")

    assert website.base_url == "https://example.com/"
    assert website.normalized_origin == "https://example.com"
    assert website.status == WebsiteStatus.INACTIVE

    assert website.verification_status == (WebsiteVerificationStatus.PENDING)


@pytest.mark.parametrize(
    "url",
    [
        "ftp://example.com",
        "http://127.0.0.1",
        "http://localhost",
        "https://example.com:444",
    ],
)
def test_invalid_registration_urls(url: str) -> None:
    with pytest.raises(InvalidWebsiteError):
        register_website(url=url)


def test_registration_query_rejected() -> None:
    with pytest.raises(InvalidWebsiteError):
        register_website(url="https://example.com/?token=synthetic")


def test_mismatched_origin_rejected() -> None:
    website = register_website()

    with pytest.raises(InvalidWebsiteError):
        replace(
            website,
            normalized_origin="https://other.example.com",
        )


@pytest.mark.parametrize(
    "status",
    [
        WebsiteStatus.INACTIVE,
        WebsiteStatus.ARCHIVED,
    ],
)
def test_inactive_website_rejected(
    status: WebsiteStatus,
) -> None:
    website = replace(
        register_website(),
        status=status,
    )

    with pytest.raises(WebsiteNotActiveError):
        website.require_active()


def test_active_website_status() -> None:
    website = replace(
        register_website(),
        status=WebsiteStatus.ACTIVE,
    )

    assert website.is_active
    website.require_active()


@pytest.mark.parametrize(
    "name",
    ["   ", "x" * 151],
)
def test_invalid_website_name(name: str) -> None:
    with pytest.raises(InvalidWebsiteError):
        register_website(name=name)
