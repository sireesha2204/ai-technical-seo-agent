"""Technical SEO finding persistence model."""

from datetime import datetime
from enum import StrEnum
from uuid import UUID, uuid4

from sqlalchemy import (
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
from sqlalchemy.orm import Mapped, mapped_column, validates

from app.infrastructure.database.base import Base


class FindingPriority(StrEnum):
    """Technical finding priority."""

    P0 = "P0"
    P1 = "P1"
    P2 = "P2"
    P3 = "P3"
    P4 = "P4"


class FindingStatus(StrEnum):
    """Technical finding lifecycle status."""

    SUSPECTED = "SUSPECTED"
    CONFIRMED = "CONFIRMED"
    UNRESOLVED = "UNRESOLVED"
    REMEDIATION_PROPOSED = "REMEDIATION_PROPOSED"
    RESOLVED = "RESOLVED"
    REGRESSED = "REGRESSED"
    DISMISSED = "DISMISSED"


PRIORITY_VALUES = ", ".join(f"'{priority.value}'" for priority in FindingPriority)

FINDING_STATUS_VALUES = ", ".join(f"'{status.value}'" for status in FindingStatus)


class TechnicalFinding(Base):
    """Technical SEO issue detected during automation."""

    __tablename__ = "technical_findings"

    __table_args__ = (
        UniqueConstraint(
            "project_id",
            "id",
            name="uq_technical_findings_project_id",
        ),
        UniqueConstraint(
            "project_id",
            "website_id",
            "execution_id",
            "id",
            name="uq_technical_findings_scope_id",
        ),
        ForeignKeyConstraint(
            ["project_id", "website_id", "execution_id"],
            [
                "agent_executions.project_id",
                "agent_executions.website_id",
                "agent_executions.id",
            ],
            name="fk_technical_findings_execution_scope",
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            ["project_id", "crawl_page_id"],
            [
                "crawl_pages.project_id",
                "crawl_pages.id",
            ],
            name="fk_technical_findings_page_scope",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            f"priority IN ({PRIORITY_VALUES})",
            name="valid_priority",
        ),
        CheckConstraint(
            f"finding_status IN ({FINDING_STATUS_VALUES})",
            name="valid_finding_status",
        ),
        CheckConstraint(
            "length(finding_fingerprint) BETWEEN 1 AND 128",
            name="valid_fingerprint_length",
        ),
        Index(
            "ix_technical_findings_website_issue",
            "website_id",
            "issue_code",
        ),
        Index(
            "ix_technical_findings_project_priority",
            "project_id",
            "priority",
        ),
        Index(
            "ix_technical_findings_website_fingerprint",
            "website_id",
            "finding_fingerprint",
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
    )

    website_id: Mapped[UUID] = mapped_column(
        Uuid,
        nullable=False,
    )

    execution_id: Mapped[UUID] = mapped_column(
        Uuid,
        nullable=False,
        index=True,
    )

    crawl_page_id: Mapped[UUID | None] = mapped_column(
        Uuid,
        nullable=True,
        index=True,
    )

    issue_code: Mapped[str] = mapped_column(
        String(80),
        nullable=False,
    )

    issue_category: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    issue_title: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    issue_description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    affected_resource: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    priority: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
    )

    confidence_level: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    finding_status: Mapped[str] = mapped_column(
        String(30),
        default=FindingStatus.SUSPECTED.value,
        server_default=FindingStatus.SUSPECTED.value,
        nullable=False,
    )

    finding_fingerprint: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    detected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    @validates("priority")
    def validate_priority(self, key: str, value: str) -> str:
        return FindingPriority(value).value

    @validates("finding_status")
    def validate_finding_status(self, key: str, value: str) -> str:
        return FindingStatus(value).value
