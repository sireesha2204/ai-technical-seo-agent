"""Technical SEO report persistence model."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    JSON,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    String,
    Text,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, validates

from app.infrastructure.database.base import Base


class Report(Base):
    """Versioned technical SEO automation report."""

    __tablename__ = "reports"

    __table_args__ = (
        UniqueConstraint(
            "execution_id",
            "report_type",
            "report_version",
            name="uq_reports_execution_version",
        ),
        ForeignKeyConstraint(
            ["project_id", "website_id", "execution_id"],
            [
                "agent_executions.project_id",
                "agent_executions.website_id",
                "agent_executions.id",
            ],
            name="fk_reports_execution_scope",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "report_version >= 1",
            name="valid_report_version",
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
        index=True,
    )

    execution_id: Mapped[UUID] = mapped_column(
        Uuid,
        nullable=False,
        index=True,
    )

    report_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    report_version: Mapped[int] = mapped_column(
        nullable=False,
    )

    report_summary: Mapped[dict[str, object]] = mapped_column(
        JSON(none_as_null=True).with_variant(JSONB(none_as_null=True), "postgresql"),
        nullable=False,
    )

    storage_reference: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    report_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    generated_at: Mapped[datetime] = mapped_column(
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
        except (ValueError, TypeError, AttributeError) as exc:
            raise ValueError("Report storage reference must be an opaque UUID.") from exc
