"""Verify evidence persistence and finding associations."""

from uuid import uuid4

import pytest
from sqlalchemy import ForeignKeyConstraint, UniqueConstraint
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from app.models import (
    EvidenceRecord,
    FindingEvidence,
    TechnicalFinding,
)


@pytest.mark.unit
def test_create_structured_evidence() -> None:
    evidence = EvidenceRecord(
        project_id=uuid4(),
        website_id=uuid4(),
        execution_id=uuid4(),
        evidence_type="HTTP_RESPONSE",
        source_resource="https://example.com/missing",
        collection_method="http_client",
        tool_version="1.0.0",
        structured_observation={"http_status": 404},
        sensitivity_classification="internal",
    )

    assert evidence.evidence_type == "HTTP_RESPONSE"
    assert evidence.structured_observation["http_status"] == 404


@pytest.mark.unit
def test_valid_storage_reference() -> None:
    reference = str(uuid4())

    evidence = EvidenceRecord(
        storage_reference=reference,
    )

    assert evidence.storage_reference == reference


@pytest.mark.unit
def test_nullable_storage_reference() -> None:
    evidence = EvidenceRecord(storage_reference=None)

    assert evidence.storage_reference is None


@pytest.mark.unit
@pytest.mark.parametrize(
    "reference",
    [
        "https://example.com/evidence",
        "C:/private/evidence.json",
        "/etc/passwd",
        "../private/file",
        "",
    ],
)
def test_invalid_storage_reference(reference: str) -> None:
    with pytest.raises(ValueError):
        EvidenceRecord(storage_reference=reference)


@pytest.mark.unit
def test_create_finding_evidence() -> None:
    finding_id = uuid4()
    evidence_id = uuid4()

    association = FindingEvidence(
        project_id=uuid4(),
        finding_id=finding_id,
        evidence_id=evidence_id,
        relationship_type="supporting",
    )

    assert association.finding_id == finding_id
    assert association.evidence_id == evidence_id


@pytest.mark.unit
def test_finding_evidence_composite_primary_key() -> None:
    columns = list(FindingEvidence.__table__.primary_key.columns.keys())

    assert columns == ["finding_id", "evidence_id"]


@pytest.mark.unit
def test_finding_project_scope_unique_key() -> None:
    assert any(
        isinstance(item, UniqueConstraint) and list(item.columns.keys()) == ["project_id", "id"]
        for item in TechnicalFinding.__table__.constraints
    )


@pytest.mark.unit
def test_evidence_execution_scope() -> None:
    constraint = next(
        item
        for item in EvidenceRecord.__table__.constraints
        if isinstance(item, ForeignKeyConstraint)
        and item.name == "fk_evidence_records_execution_scope"
    )

    assert constraint.column_keys == [
        "project_id",
        "website_id",
        "execution_id",
    ]


@pytest.mark.unit
def test_evidence_tool_execution_scope() -> None:
    constraint = next(
        item
        for item in EvidenceRecord.__table__.constraints
        if isinstance(item, ForeignKeyConstraint) and item.name == "fk_evidence_records_tool_scope"
    )

    assert constraint.column_keys == [
        "project_id",
        "execution_id",
        "tool_execution_id",
    ]


@pytest.mark.unit
def test_association_finding_scope() -> None:
    constraint = next(
        item
        for item in FindingEvidence.__table__.constraints
        if isinstance(item, ForeignKeyConstraint)
        and item.name == "fk_finding_evidence_finding_scope"
    )

    assert [element.target_fullname for element in constraint.elements] == [
        "technical_findings.project_id",
        "technical_findings.id",
    ]


@pytest.mark.unit
def test_association_evidence_scope() -> None:
    constraint = next(
        item
        for item in FindingEvidence.__table__.constraints
        if isinstance(item, ForeignKeyConstraint)
        and item.name == "fk_finding_evidence_evidence_scope"
    )

    assert [element.target_fullname for element in constraint.elements] == [
        "evidence_records.project_id",
        "evidence_records.id",
    ]


@pytest.mark.unit
def test_postgresql_evidence_schema() -> None:
    ddl = str(CreateTable(EvidenceRecord.__table__).compile(dialect=postgresql.dialect()))

    assert "JSONB" in ddl
    assert "FOREIGN KEY" in ddl
    assert "CHECK" in ddl
    assert "BIGINT" in ddl


@pytest.mark.unit
def test_postgresql_finding_evidence_schema() -> None:
    ddl = str(CreateTable(FindingEvidence.__table__).compile(dialect=postgresql.dialect()))

    assert "PRIMARY KEY" in ddl
    assert "FOREIGN KEY" in ddl
