"""Verify website origin model validation and relationships."""

from uuid import uuid4

import pytest
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateIndex

from app.models.website import Website
from app.models.website_origin import WebsiteOrigin


@pytest.mark.unit
def test_origin_normalization() -> None:
    origin = WebsiteOrigin(
        website_id=uuid4(),
        scheme="HTTPS",
        hostname="EXAMPLE.COM.",
        port=443,
    )

    assert origin.scheme == "https"
    assert origin.hostname == "example.com"
    assert origin.port == 443


@pytest.mark.unit
@pytest.mark.parametrize(
    "scheme",
    ["ftp", "file", "javascript", ""],
)
def test_invalid_scheme(scheme: str) -> None:
    with pytest.raises(ValueError):
        WebsiteOrigin(scheme=scheme)


@pytest.mark.unit
@pytest.mark.parametrize(
    "hostname",
    ["", "*.example.com", "https://example.com", "a..com"],
)
def test_invalid_hostname(hostname: str) -> None:
    with pytest.raises(ValueError):
        WebsiteOrigin(hostname=hostname)


@pytest.mark.unit
@pytest.mark.parametrize("port", [0, -1, 65536, True])
def test_invalid_port(port: int) -> None:
    with pytest.raises(ValueError):
        WebsiteOrigin(port=port)


@pytest.mark.unit
def test_website_origin_relationship() -> None:
    website = Website(
        project_id=uuid4(),
        name="Example Website",
        primary_url="https://example.com",
    )

    origin = WebsiteOrigin(
        scheme="https",
        hostname="example.com",
        port=443,
    )

    website.origins.append(origin)

    assert origin.website is website
    assert origin in website.origins


@pytest.mark.unit
def test_primary_origin_unique_index() -> None:
    index = next(
        item
        for item in WebsiteOrigin.__table__.indexes
        if item.name == "uq_website_origins_primary"
    )

    statement = str(CreateIndex(index).compile(dialect=postgresql.dialect()))

    assert index.unique
    assert "WHERE is_primary" in statement
