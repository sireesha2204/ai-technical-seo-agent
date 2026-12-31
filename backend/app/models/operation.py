"""Skill and tool execution persistence models."""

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


class SkillExecution(Base):
    """Execution history of an automation skill."""

    __tablename__ = "skill_executions"

    __table_args__ = (
        UniqueConstraint(
            "project_id",
            "execution_id",
            "id",
            name="uq_skill_executions_scope_id",
        ),
        ForeignKeyConstraint(
            ["project_id", "execution_id"],
            [
                "agent_executions.project_id",
                "agent_executions.id",
            ],
            name="fk_skill_executions_execution_scope",
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            ["project_id", "plan_step_id"],
            [
                "plan_steps.project_id",
                "plan_steps.id",
            ],
            name="fk_skill_executions_step_scope",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "completed_at IS NULL OR completed_at >= started_at",
            name="valid_completion_time",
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

    plan_step_id: Mapped[UUID | None] = mapped_column(
        Uuid,
        nullable=True,
    )

    skill_code: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    skill_version: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    operation_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    input_summary: Mapped[dict[str, object]] = mapped_column(
        JSON(none_as_null=True).with_variant(JSONB(none_as_null=True), "postgresql"),
        nullable=False,
    )

    result_summary: Mapped[dict[str, object]] = mapped_column(
        JSON(none_as_null=True).with_variant(JSONB(none_as_null=True), "postgresql"),
        nullable=False,
    )

    error_details: Mapped[dict[str, object] | None] = mapped_column(
        JSON(none_as_null=True).with_variant(JSONB(none_as_null=True), "postgresql"),
        nullable=True,
    )

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )


class ToolExecution(Base):
    """Individual tool invocation and operation result."""

    __tablename__ = "tool_executions"

    __table_args__ = (
        UniqueConstraint(
            "project_id",
            "execution_id",
            "id",
            name="uq_tool_executions_scope_id",
        ),
        UniqueConstraint(
            "execution_id",
            "operation_key",
            name="uq_tool_executions_operation_key",
        ),
        ForeignKeyConstraint(
            ["project_id", "execution_id"],
            [
                "agent_executions.project_id",
                "agent_executions.id",
            ],
            name="fk_tool_executions_execution_scope",
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            ["project_id", "execution_id", "skill_execution_id"],
            [
                "skill_executions.project_id",
                "skill_executions.execution_id",
                "skill_executions.id",
            ],
            name="fk_tool_executions_skill_scope",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "length(operation_key) BETWEEN 1 AND 256",
            name="valid_operation_key_length",
        ),
        CheckConstraint(
            "completed_at IS NULL OR completed_at >= started_at",
            name="valid_completion_time",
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

    skill_execution_id: Mapped[UUID | None] = mapped_column(
        Uuid,
        nullable=True,
        index=True,
    )

    tool_code: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    tool_version: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    operation_key: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    operation_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    sanitized_arguments: Mapped[dict[str, object]] = mapped_column(
        JSON(none_as_null=True).with_variant(JSONB(none_as_null=True), "postgresql"),
        nullable=False,
    )

    result_summary: Mapped[dict[str, object]] = mapped_column(
        JSON(none_as_null=True).with_variant(JSONB(none_as_null=True), "postgresql"),
        nullable=False,
    )

    resource_usage: Mapped[dict[str, object]] = mapped_column(
        JSON(none_as_null=True).with_variant(JSONB(none_as_null=True), "postgresql"),
        nullable=False,
    )

    error_details: Mapped[dict[str, object] | None] = mapped_column(
        JSON(none_as_null=True).with_variant(JSONB(none_as_null=True), "postgresql"),
        nullable=True,
    )

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
