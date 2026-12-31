"""Automation goal and execution persistence models."""

from datetime import datetime
from enum import StrEnum
from uuid import UUID, uuid4

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    String,
    Text,
    UniqueConstraint,
    Uuid,
    false,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, validates

from app.infrastructure.database.base import Base


class ExecutionState(StrEnum):
    """Canonical automation workflow states."""

    CREATED = "CREATED"
    VALIDATING = "VALIDATING"
    PLANNING = "PLANNING"
    RUNNING = "RUNNING"
    INVESTIGATING = "INVESTIGATING"
    AWAITING_USER_INPUT = "AWAITING_USER_INPUT"
    AWAITING_APPROVAL = "AWAITING_APPROVAL"
    PREPARING_MODIFICATION = "PREPARING_MODIFICATION"
    MODIFYING = "MODIFYING"
    VERIFYING = "VERIFYING"
    RECOVERING = "RECOVERING"
    REPORTING = "REPORTING"
    COMPLETED = "COMPLETED"
    PARTIALLY_COMPLETED = "PARTIALLY_COMPLETED"
    BLOCKED = "BLOCKED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"
    ESCALATED = "ESCALATED"


STATE_VALUES = ", ".join(f"'{state.value}'" for state in ExecutionState)


class AgentGoal(Base):
    """Requested automation objective."""

    __tablename__ = "agent_goals"

    __table_args__ = (
        UniqueConstraint(
            "project_id",
            "website_id",
            "id",
            name="uq_agent_goals_scope_id",
        ),
        ForeignKeyConstraint(
            ["project_id", "website_id"],
            ["websites.project_id", "websites.id"],
            ondelete="RESTRICT",
            name="fk_agent_goals_website_scope",
        ),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)

    project_id: Mapped[UUID] = mapped_column(
        ForeignKey("projects.id", ondelete="RESTRICT"),
        index=True,
        nullable=False,
    )

    website_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)

    requested_by: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    original_request: Mapped[str] = mapped_column(Text, nullable=False)

    intent_type: Mapped[str] = mapped_column(String(60), nullable=False)

    structured_objective: Mapped[dict[str, object]] = mapped_column(
        JSON().with_variant(JSONB(), "postgresql"),
        nullable=False,
    )

    user_constraints: Mapped[dict[str, object]] = mapped_column(
        JSON().with_variant(JSONB(), "postgresql"),
        nullable=False,
    )

    acceptance_criteria: Mapped[dict[str, object] | list[object]] = mapped_column(
        JSON().with_variant(JSONB(), "postgresql"),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


class AgentExecution(Base):
    """Durable automation execution record."""

    __tablename__ = "agent_executions"

    __table_args__ = (
        UniqueConstraint(
            "project_id",
            "id",
            name="uq_agent_executions_project_id",
        ),
        UniqueConstraint(
            "project_id",
            "website_id",
            "id",
            name="uq_agent_executions_scope_id",
        ),
        ForeignKeyConstraint(
            ["project_id", "website_id", "goal_id"],
            [
                "agent_goals.project_id",
                "agent_goals.website_id",
                "agent_goals.id",
            ],
            ondelete="RESTRICT",
            name="fk_agent_executions_goal_scope",
        ),
        ForeignKeyConstraint(
            [
                "project_id",
                "website_id",
                "parent_execution_id",
            ],
            [
                "agent_executions.project_id",
                "agent_executions.website_id",
                "agent_executions.id",
            ],
            ondelete="RESTRICT",
            name="fk_agent_executions_parent_scope",
        ),
        CheckConstraint(
            f"current_state IN ({STATE_VALUES})",
            name="valid_state",
        ),
        CheckConstraint(
            "state_version >= 1",
            name="valid_state_version",
        ),
        CheckConstraint(
            "policy_version >= 1",
            name="valid_policy_version",
        ),
        CheckConstraint(
            "active_plan_version IS NULL OR active_plan_version >= 1",
            name="valid_plan_version",
        ),
        CheckConstraint(
            "parent_execution_id IS NULL OR parent_execution_id <> id",
            name="valid_parent_execution",
        ),
        Index(
            "ix_agent_executions_project_state",
            "project_id",
            "current_state",
        ),
        Index(
            "ix_agent_executions_website_created",
            "website_id",
            "created_at",
        ),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)

    project_id: Mapped[UUID] = mapped_column(
        ForeignKey("projects.id", ondelete="RESTRICT"),
        nullable=False,
    )

    website_id: Mapped[UUID] = mapped_column(Uuid, nullable=False)

    goal_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, index=True)

    initiated_by: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    service_identity_reference: Mapped[str] = mapped_column(Text, nullable=False)

    parent_execution_id: Mapped[UUID | None] = mapped_column(Uuid, nullable=True)

    current_state: Mapped[str] = mapped_column(
        String(40),
        default=ExecutionState.CREATED.value,
        server_default=ExecutionState.CREATED.value,
        nullable=False,
    )

    state_version: Mapped[int] = mapped_column(
        default=1,
        server_default="1",
        nullable=False,
    )

    execution_mode: Mapped[str] = mapped_column(String(30), nullable=False)

    active_plan_version: Mapped[int | None] = mapped_column(nullable=True)

    policy_version: Mapped[int] = mapped_column(nullable=False)

    cancellation_requested: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=false(),
        nullable=False,
    )

    final_outcome_reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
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

    @validates("current_state")
    def validate_current_state(self, key: str, value: str) -> str:
        return ExecutionState(value).value
