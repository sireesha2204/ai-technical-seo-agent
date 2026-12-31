"""Website performance measurement persistence model."""

from datetime import datetime
from decimal import Decimal, InvalidOperation
from enum import StrEnum
from uuid import UUID, uuid4

from sqlalchemy import (
    JSON,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Numeric,
    String,
    Text,
    Uuid,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, validates

from app.infrastructure.database.base import Base


class MeasurementType(StrEnum):
    """Source environment of a performance measurement."""

    LAB = "LAB"
    FIELD = "FIELD"


class PerformanceMeasurement(Base):
    """Observed website performance measurements."""

    __tablename__ = "performance_measurements"

    __table_args__ = (
        ForeignKeyConstraint(
            [
                "project_id",
                "website_id",
                "execution_id",
                "evidence_id",
            ],
            [
                "evidence_records.project_id",
                "evidence_records.website_id",
                "evidence_records.execution_id",
                "evidence_records.id",
            ],
            name="fk_performance_measurements_evidence_scope",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "measurement_type IN ('LAB', 'FIELD')",
            name="valid_measurement_type",
        ),
        CheckConstraint(
            "performance_score IS NULL OR performance_score BETWEEN 0 AND 100",
            name="valid_performance_score",
        ),
        CheckConstraint(
            "lcp_ms IS NULL OR lcp_ms >= 0",
            name="valid_lcp",
        ),
        CheckConstraint(
            "inp_ms IS NULL OR inp_ms >= 0",
            name="valid_inp",
        ),
        CheckConstraint(
            "cls IS NULL OR cls >= 0",
            name="valid_cls",
        ),
        CheckConstraint(
            "tbt_ms IS NULL OR tbt_ms >= 0",
            name="valid_tbt",
        ),
        CheckConstraint(
            "ttfb_ms IS NULL OR ttfb_ms >= 0",
            name="valid_ttfb",
        ),
        CheckConstraint(
            "measurement_type <> 'FIELD' OR tbt_ms IS NULL",
            name="field_tbt_unavailable",
        ),
        Index(
            "ix_performance_measurements_website_time",
            "website_id",
            "measured_at",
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
        index=True,
    )

    evidence_id: Mapped[UUID] = mapped_column(
        Uuid,
        nullable=False,
        index=True,
    )

    page_url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    measurement_source: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    measurement_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    device_profile: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    performance_score: Mapped[Decimal | None] = mapped_column(
        Numeric,
        nullable=True,
    )

    lcp_ms: Mapped[Decimal | None] = mapped_column(
        Numeric,
        nullable=True,
    )

    inp_ms: Mapped[Decimal | None] = mapped_column(
        Numeric,
        nullable=True,
    )

    cls: Mapped[Decimal | None] = mapped_column(
        Numeric,
        nullable=True,
    )

    tbt_ms: Mapped[Decimal | None] = mapped_column(
        Numeric,
        nullable=True,
    )

    ttfb_ms: Mapped[Decimal | None] = mapped_column(
        Numeric,
        nullable=True,
    )

    measurement_configuration: Mapped[dict[str, object]] = mapped_column(
        JSON(none_as_null=True).with_variant(JSONB(none_as_null=True), "postgresql"),
        nullable=False,
    )

    measurement_period: Mapped[dict[str, object] | None] = mapped_column(
        JSON(none_as_null=True).with_variant(JSONB(none_as_null=True), "postgresql"),
        nullable=True,
    )

    measured_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    @validates("measurement_type")
    def validate_measurement_type(self, key: str, value: str) -> str:
        return MeasurementType(value).value

    @validates(
        "performance_score",
        "lcp_ms",
        "inp_ms",
        "cls",
        "tbt_ms",
        "ttfb_ms",
    )
    def validate_metric(self, key: str, value: Decimal | None) -> Decimal | None:
        if value is None:
            return None

        try:
            normalized = Decimal(str(value))
        except (InvalidOperation, ValueError) as exc:
            raise ValueError("Invalid measurement value.") from exc

        if not normalized.is_finite() or normalized < 0:
            raise ValueError("Measurement must be finite and non-negative.")

        if key == "performance_score" and normalized > 100:
            raise ValueError("Performance score must be between 0 and 100.")

        return normalized
