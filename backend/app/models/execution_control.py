"""Execution resource budgets and event history models."""

from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import (
    JSON,
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Numeric,
    String,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class ExecutionBudget(Base):
    """Resource budget associated with an automation execution."""

    __tablename__ = "execution_budgets"

    __table_args__ = (
        UniqueConstraint(
            "execution_id",
            "resource_type",
            name="uq_execution_budgets_resource",
        ),
        ForeignKeyConstraint(
            ["project_id", "execution_id"],
            [
                "agent_executions.project_id",
                "agent_executions.id",
            ],
            name="fk_execution_budgets_scope",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "resource_limit >= 0",
            name="valid_resource_limit",
        ),
        CheckConstraint(
            "reserved_amount >= 0",
            name="valid_reserved_amount",
        ),
        CheckConstraint(
            "consumed_amount >= 0",
            name="valid_consumed_amount",
        ),
        CheckConstraint(
            "reserved_amount + consumed_amount <= resource_limit",
            name="budget_not_exceeded",
        ),
        CheckConstraint(
            "version >= 1",
            name="valid_version",
        ),
        CheckConstraint(
            "resource_limit < 'Infinity'::numeric "
            "AND reserved_amount < 'Infinity'::numeric "
            "AND consumed_amount < 'Infinity'::numeric",
            name="finite_budget_values",
        ).ddl_if(dialect="postgresql"),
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

    execution_id: Mapped[UUID] = mapped_column(
        Uuid,
        nullable=False,
        index=True,
    )

    resource_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    resource_limit: Mapped[Decimal] = mapped_column(
        Numeric,
        nullable=False,
    )

    reserved_amount: Mapped[Decimal] = mapped_column(
        Numeric,
        default=Decimal("0"),
        server_default="0",
        nullable=False,
    )

    consumed_amount: Mapped[Decimal] = mapped_column(
        Numeric,
        default=Decimal("0"),
        server_default="0",
        nullable=False,
    )

    resource_unit: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    version: Mapped[int] = mapped_column(
        default=1,
        server_default="1",
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


class ExecutionEvent(Base):
    """Durable automation execution event."""

    __tablename__ = "execution_events"

    __table_args__ = (
        UniqueConstraint(
            "execution_id",
            "event_sequence",
            name="uq_execution_events_sequence",
        ),
        ForeignKeyConstraint(
            ["project_id", "execution_id"],
            [
                "agent_executions.project_id",
                "agent_executions.id",
            ],
            name="fk_execution_events_scope",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "event_sequence >= 1",
            name="valid_event_sequence",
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

    execution_id: Mapped[UUID] = mapped_column(
        Uuid,
        nullable=False,
        index=True,
    )

    event_type: Mapped[str] = mapped_column(
        String(60),
        nullable=False,
    )

    event_sequence: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
    )

    event_data: Mapped[dict[str, object]] = mapped_column(
        JSON(none_as_null=True).with_variant(JSONB(none_as_null=True), "postgresql"),
        nullable=False,
    )

    correlation_id: Mapped[UUID] = mapped_column(
        Uuid,
        nullable=False,
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
