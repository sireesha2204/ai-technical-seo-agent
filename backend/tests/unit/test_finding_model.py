"""Verify technical SEO finding model contracts."""

from uuid import uuid4

import pytest
from sqlalchemy import ForeignKeyConstraint
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from app.models import (
    FindingPriority,
    FindingStatus,
    TechnicalFinding,
)


@pytest.mark.unit
def test_create_technical_finding() -> None:
    finding = TechnicalFinding(
        project_id=uuid4(),
        website_id=uuid4(),
        execution_id=uuid4(),
        issue_code="BROKEN_INTERNAL_LINK",
        issue_category="LINK_ANALYSIS",
        issue_title="Broken internal link",
        issue_description="An internal destination returned 404.",
        affected_resource="https://example.com/missing",
        priority="P1",
        confidence_level="HIGH",
        finding_status="SUSPECTED",
        finding_fingerprint="example-fingerprint",
    )

    assert finding.priority == "P1"
    assert finding.issue_code == "BROKEN_INTERNAL_LINK"
    assert finding.finding_status == "SUSPECTED"


@pytest.mark.unit
@pytest.mark.parametrize(
    "priority",
    ["P0", "P1", "P2", "P3", "P4"],
)
def test_valid_finding_priority(priority: str) -> None:
    finding = TechnicalFinding(priority=priority)

    assert finding.priority == priority


@pytest.mark.unit
@pytest.mark.parametrize(
    "priority",
    ["P5", "", "UNKNOWN", "HIGH"],
)
def test_invalid_finding_priority(priority: str) -> None:
    with pytest.raises(ValueError):
        TechnicalFinding(priority=priority)


@pytest.mark.unit
@pytest.mark.parametrize("status", list(FindingStatus))
def test_valid_finding_status(
    status: FindingStatus,
) -> None:
    finding = TechnicalFinding(
        finding_status=status.value,
    )

    assert finding.finding_status == status.value


@pytest.mark.unit
@pytest.mark.parametrize(
    "status",
    ["UNKNOWN", "", "OPEN", "resolved"],
)
def test_invalid_finding_status(status: str) -> None:
    with pytest.raises(ValueError):
        TechnicalFinding(finding_status=status)


@pytest.mark.unit
def test_priority_enumeration() -> None:
    assert [item.value for item in FindingPriority] == [
        "P0",
        "P1",
        "P2",
        "P3",
        "P4",
    ]


@pytest.mark.unit
def test_default_finding_status() -> None:
    column = TechnicalFinding.__table__.c.finding_status

    assert column.default.arg == "SUSPECTED"


@pytest.mark.unit
def test_optional_crawl_page() -> None:
    assert TechnicalFinding.__table__.c.crawl_page_id.nullable


@pytest.mark.unit
def test_finding_execution_scope() -> None:
    constraint = next(
        item
        for item in TechnicalFinding.__table__.constraints
        if isinstance(item, ForeignKeyConstraint)
        and item.name == "fk_technical_findings_execution_scope"
    )

    assert constraint.column_keys == [
        "project_id",
        "website_id",
        "execution_id",
    ]

    assert [element.target_fullname for element in constraint.elements] == [
        "agent_executions.project_id",
        "agent_executions.website_id",
        "agent_executions.id",
    ]


@pytest.mark.unit
def test_finding_page_scope() -> None:
    constraint = next(
        item
        for item in TechnicalFinding.__table__.constraints
        if isinstance(item, ForeignKeyConstraint)
        and item.name == "fk_technical_findings_page_scope"
    )

    assert constraint.column_keys == [
        "project_id",
        "crawl_page_id",
    ]


@pytest.mark.unit
def test_finding_indexes() -> None:
    names = {index.name for index in TechnicalFinding.__table__.indexes}

    assert "ix_technical_findings_website_issue" in names
    assert "ix_technical_findings_project_priority" in names
    assert "ix_technical_findings_website_fingerprint" in names


@pytest.mark.unit
def test_postgresql_finding_schema() -> None:
    ddl = str(CreateTable(TechnicalFinding.__table__).compile(dialect=postgresql.dialect()))

    assert "technical_findings" in ddl
    assert "FOREIGN KEY" in ddl
    assert "CHECK" in ddl
    assert "finding_fingerprint" in ddl
