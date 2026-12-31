"""Verify website registration and authorization contracts."""

from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import (
    CheckConstraint,
    ForeignKeyConstraint,
    UniqueConstraint,
)
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from app.models import (
    Website,
    WebsiteAuthorization,
    WebsiteConfiguration,
)


@pytest.mark.unit
def test_create_registered_website() -> None:
    website = Website(
        project_id=uuid4(),
        website_name="Example Website",
        base_url="https://example.com/",
        normalized_origin="https://example.com",
        environment="PRODUCTION",
        created_by=uuid4(),
        status="inactive",
    )

    assert website.website_name == "Example Website"
    assert website.environment == "PRODUCTION"
    assert website.status == "inactive"


@pytest.mark.unit
def test_website_legacy_aliases() -> None:
    website = Website(
        name="Example Website",
        primary_url="https://example.com",
    )

    assert website.website_name == "Example Website"
    assert website.base_url == "https://example.com"


@pytest.mark.unit
def test_website_default_inactive() -> None:
    assert Website.__table__.c.status.default.arg == "inactive"


@pytest.mark.unit
def test_website_verification_default() -> None:
    assert Website.__table__.c.verification_status.default.arg == "pending"


@pytest.mark.unit
def test_create_website_authorization() -> None:
    authorization = WebsiteAuthorization(
        project_id=uuid4(),
        website_id=uuid4(),
        authorization_method="DNS_VERIFICATION",
        authorized_scope={"hostname": "example.com"},
        allowed_operations=["read", "analyze"],
        evidence_reference=str(uuid4()),
        authorization_status="pending",
    )

    assert authorization.authorization_status == "pending"
    assert "read" in authorization.allowed_operations


@pytest.mark.unit
def test_authorization_default_pending() -> None:
    column = WebsiteAuthorization.__table__.c.authorization_status

    assert column.default.arg == "pending"


@pytest.mark.unit
def test_authorization_optional_fields() -> None:
    table = WebsiteAuthorization.__table__

    assert table.c.verified_by.nullable
    assert table.c.verified_at.nullable
    assert table.c.expires_at.nullable
    assert table.c.revoked_at.nullable


@pytest.mark.unit
def test_authorization_project_scope() -> None:
    constraint = next(
        item
        for item in WebsiteAuthorization.__table__.constraints
        if isinstance(item, ForeignKeyConstraint) and item.name == "fk_website_authorizations_scope"
    )

    assert constraint.column_keys == [
        "project_id",
        "website_id",
    ]

    assert [element.target_fullname for element in constraint.elements] == [
        "websites.project_id",
        "websites.id",
    ]


@pytest.mark.unit
def test_create_website_configuration() -> None:
    configuration = WebsiteConfiguration(
        project_id=uuid4(),
        website_id=uuid4(),
        configuration_version=1,
        crawl_max_pages=100,
        crawl_max_depth=3,
        request_timeout_seconds=10,
        requests_per_second=Decimal("1.0"),
        respect_robots_txt=True,
        allowed_resource_origins=["https://example.com"],
        execution_mode="read_only",
        configuration_data={},
        created_by=uuid4(),
    )

    assert configuration.crawl_max_pages == 100
    assert configuration.crawl_max_depth == 3
    assert configuration.respect_robots_txt is True


@pytest.mark.unit
def test_configuration_version_unique() -> None:
    assert any(
        isinstance(item, UniqueConstraint)
        and list(item.columns.keys()) == ["website_id", "configuration_version"]
        for item in WebsiteConfiguration.__table__.constraints
    )


@pytest.mark.unit
def test_configuration_project_scope() -> None:
    constraint = next(
        item
        for item in WebsiteConfiguration.__table__.constraints
        if isinstance(item, ForeignKeyConstraint) and item.name == "fk_website_configurations_scope"
    )

    assert constraint.column_keys == [
        "project_id",
        "website_id",
    ]


@pytest.mark.unit
@pytest.mark.parametrize(
    "expression",
    [
        "configuration_version >= 1",
        "crawl_max_pages >= 1",
        "crawl_max_depth >= 0",
        "request_timeout_seconds >= 1",
        "requests_per_second > 0",
        "respect_robots_txt",
    ],
)
def test_configuration_constraints(expression: str) -> None:
    assert any(
        isinstance(item, CheckConstraint) and expression in str(item.sqltext)
        for item in WebsiteConfiguration.__table__.constraints
    )


@pytest.mark.unit
def test_postgresql_website_schema() -> None:
    ddl = str(CreateTable(Website.__table__).compile(dialect=postgresql.dialect()))

    assert "normalized_origin" in ddl
    assert "created_by" in ddl
    assert "environment" in ddl


@pytest.mark.unit
def test_postgresql_authorization_schema() -> None:
    ddl = str(CreateTable(WebsiteAuthorization.__table__).compile(dialect=postgresql.dialect()))

    assert "JSONB" in ddl
    assert "FOREIGN KEY" in ddl
    assert "CHECK" in ddl


@pytest.mark.unit
def test_postgresql_configuration_schema() -> None:
    ddl = str(CreateTable(WebsiteConfiguration.__table__).compile(dialect=postgresql.dialect()))

    assert "JSONB" in ddl
    assert "NUMERIC" in ddl
    assert "UNIQUE" in ddl
    assert "CHECK" in ddl
