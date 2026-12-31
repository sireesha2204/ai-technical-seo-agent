"""Versioned automation planning persistence models."""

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
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class ExecutionPlan(Base):
    """Versioned plan for an automation execution."""

    __tablename__ = "execution_plans"

    __table_args__ = (
        UniqueConstraint(
            "execution_id",
            "plan_version",
            name="uq_execution_plans_version",
        ),
        UniqueConstraint(
            "project_id",
            "id",
            name="uq_execution_plans_project_id",
        ),
        ForeignKeyConstraint(
            ["project_id", "execution_id"],
            [
                "agent_executions.project_id",
                "agent_executions.id",
            ],
            name="fk_execution_plans_execution_scope",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "plan_version >= 1",
            name="valid_plan_version",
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

    plan_version: Mapped[int] = mapped_column(
        nullable=False,
    )

    objective: Mapped[dict[str, object]] = mapped_column(
        JSON().with_variant(JSONB(), "postgresql"),
        nullable=False,
    )

    plan_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    expected_outcomes: Mapped[dict[str, object] | list[object]] = mapped_column(
        JSON().with_variant(JSONB(), "postgresql"),
        nullable=False,
    )

    resource_estimate: Mapped[dict[str, object]] = mapped_column(
        JSON().with_variant(JSONB(), "postgresql"),
        nullable=False,
    )

    plan_hash: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


class PlanStep(Base):
    """Individual operation within an execution plan."""

    __tablename__ = "plan_steps"

    __table_args__ = (
        UniqueConstraint(
            "project_id",
            "id",
            name="uq_plan_steps_project_id",
        ),
        UniqueConstraint(
            "plan_id",
            "step_number",
            name="uq_plan_steps_number",
        ),
        ForeignKeyConstraint(
            ["project_id", "plan_id"],
            [
                "execution_plans.project_id",
                "execution_plans.id",
            ],
            name="fk_plan_steps_plan_scope",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "step_number >= 1",
            name="valid_step_number",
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

    plan_id: Mapped[UUID] = mapped_column(
        Uuid,
        nullable=False,
        index=True,
    )

    step_number: Mapped[int] = mapped_column(
        nullable=False,
    )

    skill_code: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    operation_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    validated_input: Mapped[dict[str, object]] = mapped_column(
        JSON().with_variant(JSONB(), "postgresql"),
        nullable=False,
    )

    dependencies: Mapped[list[object]] = mapped_column(
        JSON().with_variant(JSONB(), "postgresql"),
        nullable=False,
    )

    expected_result: Mapped[dict[str, object]] = mapped_column(
        JSON().with_variant(JSONB(), "postgresql"),
        nullable=False,
    )

    step_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
