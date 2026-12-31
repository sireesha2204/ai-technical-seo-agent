"""Evidence and finding association persistence models."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    JSON,
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    String,
    Text,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, validates

from app.infrastructure.database.base import Base


class EvidenceRecord(Base):
    """Supporting observation collected by an automation operation."""

    __tablename__ = "evidence_records"

    __table_args__ = (
        UniqueConstraint(
            "project_id",
            "id",
            name="uq_evidence_records_project_id",
        ),
        UniqueConstraint(
            "project_id",
            "website_id",
            "execution_id",
            "id",
            name="uq_evidence_records_scope_id",
        ),
        ForeignKeyConstraint(
            ["project_id", "website_id", "execution_id"],
            [
                "agent_executions.project_id",
                "agent_executions.website_id",
                "agent_executions.id",
            ],
            name="fk_evidence_records_execution_scope",
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            ["project_id", "execution_id", "tool_execution_id"],
            [
                "tool_executions.project_id",
                "tool_executions.execution_id",
                "tool_executions.id",
            ],
            name="fk_evidence_records_tool_scope",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "content_size_bytes IS NULL OR content_size_bytes >= 0",
            name="valid_content_size",
        ),
        CheckConstraint(
            "storage_reference IS NOT NULL OR structured_observation IS NOT NULL",
            name="evidence_content_present",
        ),
        Index(
            "ix_evidence_records_execution_collected",
            "execution_id",
            "collected_at",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid4,
    )

    project_id: Mapped[UUID] = mapped_column(
        ForeignKey("projects.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    website_id: Mapped[UUID] = mapped_column(
        Uuid,
        nullable=False,
    )

    execution_id: Mapped[UUID] = mapped_column(
        Uuid,
        nullable=False,
    )

    tool_execution_id: Mapped[UUID | None] = mapped_column(
        Uuid,
        nullable=True,
    )

    evidence_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    source_resource: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    collection_method: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    tool_version: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    storage_reference: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    structured_observation: Mapped[dict[str, object] | None] = mapped_column(
        JSON(none_as_null=True).with_variant(JSONB(none_as_null=True), "postgresql"),
        nullable=True,
    )

    content_hash: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    content_size_bytes: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True,
    )

    sensitivity_classification: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    retention_until: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    collected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    @validates("storage_reference")
    def validate_storage_reference(self, key: str, value: str | None) -> str | None:
        if value is None:
            return None

        try:
            return str(UUID(value))
        except (ValueError, AttributeError, TypeError) as exc:
            raise ValueError("Storage reference must be an opaque UUID.") from exc


class FindingEvidence(Base):
    """Association between a technical finding and its evidence."""

    __tablename__ = "finding_evidence"

    __table_args__ = (
        ForeignKeyConstraint(
            ["project_id", "finding_id"],
            [
                "technical_findings.project_id",
                "technical_findings.id",
            ],
            name="fk_finding_evidence_finding_scope",
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            ["project_id", "evidence_id"],
            [
                "evidence_records.project_id",
                "evidence_records.id",
            ],
            name="fk_finding_evidence_evidence_scope",
            ondelete="RESTRICT",
        ),
    )

    project_id: Mapped[UUID] = mapped_column(
        ForeignKey("projects.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    finding_id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True,
    )

    evidence_id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True,
        index=True,
    )

    relationship_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
