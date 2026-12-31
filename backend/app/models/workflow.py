"""Workflow transition and execution checkpoint models."""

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
from app.models.execution import STATE_VALUES, ExecutionState


class WorkflowTransition(Base):
    """Historical automation workflow state transition."""

    __tablename__ = "workflow_transitions"

    __table_args__ = (
        UniqueConstraint(
            "execution_id",
            "state_version",
            name="uq_workflow_transitions_version",
        ),
        ForeignKeyConstraint(
            ["project_id", "execution_id"],
            [
                "agent_executions.project_id",
                "agent_executions.id",
            ],
            name="fk_workflow_transitions_scope",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            f"previous_state IN ({STATE_VALUES})",
            name="valid_previous_state",
        ),
        CheckConstraint(
            f"next_state IN ({STATE_VALUES})",
            name="valid_next_state",
        ),
        CheckConstraint(
            "state_version >= 1",
            name="valid_state_version",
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

    previous_state: Mapped[str] = mapped_column(
        String(40),
        nullable=False,
    )

    next_state: Mapped[str] = mapped_column(
        String(40),
        nullable=False,
    )

    triggering_event: Mapped[str] = mapped_column(
        String(60),
        nullable=False,
    )

    state_version: Mapped[int] = mapped_column(
        nullable=False,
    )

    transition_reason: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    policy_result: Mapped[dict[str, object]] = mapped_column(
        JSON().with_variant(JSONB(), "postgresql"),
        nullable=False,
    )

    actor_reference: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    @validates("previous_state", "next_state")
    def validate_state(self, key: str, value: str) -> str:
        return ExecutionState(value).value


class ExecutionCheckpoint(Base):
    """Durable workflow recovery checkpoint."""

    __tablename__ = "execution_checkpoints"

    __table_args__ = (
        UniqueConstraint(
            "execution_id",
            "checkpoint_version",
            name="uq_execution_checkpoints_version",
        ),
        ForeignKeyConstraint(
            ["project_id", "execution_id"],
            [
                "agent_executions.project_id",
                "agent_executions.id",
            ],
            name="fk_execution_checkpoints_scope",
            ondelete="RESTRICT",
        ),
        ForeignKeyConstraint(
            ["execution_id", "plan_version"],
            [
                "execution_plans.execution_id",
                "execution_plans.plan_version",
            ],
            name="fk_execution_checkpoints_plan",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "checkpoint_version >= 1",
            name="valid_checkpoint_version",
        ),
        CheckConstraint(
            "plan_version >= 1",
            name="valid_plan_version",
        ),
        CheckConstraint(
            f"workflow_state IN ({STATE_VALUES})",
            name="valid_workflow_state",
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

    checkpoint_version: Mapped[int] = mapped_column(
        nullable=False,
    )

    workflow_state: Mapped[str] = mapped_column(
        String(40),
        nullable=False,
    )

    plan_version: Mapped[int] = mapped_column(
        nullable=False,
    )

    checkpoint_data: Mapped[dict[str, object]] = mapped_column(
        JSON().with_variant(JSONB(), "postgresql"),
        nullable=False,
    )

    integrity_hash: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    @validates("workflow_state")
    def validate_workflow_state(self, key: str, value: str) -> str:
        return ExecutionState(value).value
