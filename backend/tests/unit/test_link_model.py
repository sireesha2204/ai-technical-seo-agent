"""Verify link observation persistence contracts."""

from uuid import uuid4

import pytest
from sqlalchemy import CheckConstraint, ForeignKeyConstraint
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from app.models import LinkObservation


@pytest.mark.unit
def test_create_internal_link() -> None:
    link = LinkObservation(
        project_id=uuid4(),
        source_page_id=uuid4(),
        destination_url="https://example.com/services",
        normalized_destination="https://example.com/services",
        link_type="internal",
        anchor_text="Services",
        rel_attributes=[],
        observed_http_status=200,
        validation_status="valid",
    )

    assert link.link_type == "internal"
    assert link.observed_http_status == 200


@pytest.mark.unit
def test_create_broken_link_observation() -> None:
    link = LinkObservation(
        project_id=uuid4(),
        source_page_id=uuid4(),
        destination_url="https://example.com/missing",
        normalized_destination="https://example.com/missing",
        link_type="internal",
        rel_attributes=[],
        observed_http_status=404,
        validation_status="broken",
    )

    assert link.observed_http_status == 404
    assert link.validation_status == "broken"


@pytest.mark.unit
def test_nullable_link_observation_fields() -> None:
    table = LinkObservation.__table__

    assert table.c.anchor_text.nullable
    assert table.c.observed_http_status.nullable

    assert not table.c.destination_url.nullable
    assert not table.c.source_page_id.nullable


@pytest.mark.unit
def test_link_project_scope() -> None:
    constraint = next(
        item
        for item in LinkObservation.__table__.constraints
        if isinstance(item, ForeignKeyConstraint) and item.name == "fk_link_observations_page_scope"
    )

    assert constraint.column_keys == [
        "project_id",
        "source_page_id",
    ]

    assert [element.target_fullname for element in constraint.elements] == [
        "crawl_pages.project_id",
        "crawl_pages.id",
    ]


@pytest.mark.unit
def test_link_http_status_constraint() -> None:
    assert any(
        isinstance(item, CheckConstraint)
        and "observed_http_status BETWEEN 100 AND 599" in str(item.sqltext)
        for item in LinkObservation.__table__.constraints
    )


@pytest.mark.unit
def test_postgresql_link_schema() -> None:
    ddl = str(CreateTable(LinkObservation.__table__).compile(dialect=postgresql.dialect()))

    assert "JSONB" in ddl
    assert "FOREIGN KEY" in ddl
    assert "CHECK" in ddl
