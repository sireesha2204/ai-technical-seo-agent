"""Verify report and audit event persistence contracts."""

from uuid import uuid4

import pytest
from sqlalchemy import ForeignKeyConstraint, UniqueConstraint
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from app.models import AuditEvent, Report


@pytest.mark.unit
def test_create_technical_seo_report() -> None:
    report = Report(
        project_id=uuid4(),
        website_id=uuid4(),
        execution_id=uuid4(),
        report_type="TECHNICAL_SEO_AUDIT",
        report_version=1,
        report_summary={
            "total_findings": 15,
            "high_priority": 3,
        },
        report_status="generated",
    )

    assert report.report_version == 1
    assert report.report_summary["total_findings"] == 15


@pytest.mark.unit
def test_report_storage_reference() -> None:
    reference = str(uuid4())

    report = Report(storage_reference=reference)

    assert report.storage_reference == reference


@pytest.mark.unit
def test_nullable_report_storage_reference() -> None:
    report = Report(storage_reference=None)

    assert report.storage_reference is None


@pytest.mark.unit
@pytest.mark.parametrize(
    "reference",
    [
        "https://example.com/report.pdf",
        "C:/private/report.pdf",
        "/private/report.pdf",
        "../report.pdf",
        "",
    ],
)
def test_invalid_report_storage_reference(reference: str) -> None:
    with pytest.raises(ValueError):
        Report(storage_reference=reference)


@pytest.mark.unit
def test_report_version_uniqueness() -> None:
    assert any(
        isinstance(item, UniqueConstraint)
        and list(item.columns.keys()) == ["execution_id", "report_type", "report_version"]
        for item in Report.__table__.constraints
    )


@pytest.mark.unit
def test_report_execution_scope() -> None:
    constraint = next(
        item
        for item in Report.__table__.constraints
        if isinstance(item, ForeignKeyConstraint) and item.name == "fk_reports_execution_scope"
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
def test_create_audit_event() -> None:
    correlation_id = uuid4()

    event = AuditEvent(
        project_id=uuid4(),
        actor_reference="example-user",
        event_type="WEBSITE_AUTHORIZATION_CHECK",
        resource_type="WEBSITE",
        resource_reference=str(uuid4()),
        action_type="READ",
        authorization_result="ALLOW",
        sanitized_event_data={"policy_version": 1},
        correlation_id=correlation_id,
    )

    assert event.authorization_result == "ALLOW"
    assert event.correlation_id == correlation_id


@pytest.mark.unit
def test_system_level_audit_event() -> None:
    event = AuditEvent(
        project_id=None,
        actor_reference="system-worker",
        event_type="SYSTEM_STARTED",
        resource_type="SYSTEM",
        resource_reference="backend",
        action_type="START",
        authorization_result="ALLOW",
        sanitized_event_data={},
        correlation_id=uuid4(),
    )

    assert event.project_id is None


@pytest.mark.unit
def test_audit_required_fields() -> None:
    table = AuditEvent.__table__

    assert not table.c.actor_reference.nullable
    assert not table.c.event_type.nullable
    assert not table.c.authorization_result.nullable
    assert not table.c.sanitized_event_data.nullable
    assert not table.c.correlation_id.nullable


@pytest.mark.unit
def test_postgresql_report_schema() -> None:
    ddl = str(CreateTable(Report.__table__).compile(dialect=postgresql.dialect()))

    assert "JSONB" in ddl
    assert "FOREIGN KEY" in ddl
    assert "UNIQUE" in ddl
    assert "CHECK" in ddl


@pytest.mark.unit
def test_postgresql_audit_schema() -> None:
    ddl = str(CreateTable(AuditEvent.__table__).compile(dialect=postgresql.dialect()))

    assert "JSONB" in ddl
    assert "FOREIGN KEY" in ddl
    assert "correlation_id" in ddl
