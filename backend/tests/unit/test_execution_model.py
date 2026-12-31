"""Verify automation goal and execution model contracts."""

from uuid import uuid4

import pytest
from sqlalchemy import ForeignKeyConstraint, UniqueConstraint
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from app.models import (
    AgentExecution,
    AgentGoal,
    ExecutionState,
    Website,
)

EXPECTED_STATES = [
    "CREATED",
    "VALIDATING",
    "PLANNING",
    "RUNNING",
    "INVESTIGATING",
    "AWAITING_USER_INPUT",
    "AWAITING_APPROVAL",
    "PREPARING_MODIFICATION",
    "MODIFYING",
    "VERIFYING",
    "RECOVERING",
    "REPORTING",
    "COMPLETED",
    "PARTIALLY_COMPLETED",
    "BLOCKED",
    "FAILED",
    "CANCELLED",
    "ESCALATED",
]


@pytest.mark.unit
def test_canonical_execution_states() -> None:
    assert [state.value for state in ExecutionState] == EXPECTED_STATES


@pytest.mark.unit
@pytest.mark.parametrize("state", EXPECTED_STATES)
def test_valid_execution_state(state: str) -> None:
    execution = AgentExecution(current_state=state)

    assert execution.current_state == state


@pytest.mark.unit
@pytest.mark.parametrize(
    "state",
    ["UNKNOWN", "", "running", "QUEUED"],
)
def test_invalid_execution_state(state: str) -> None:
    with pytest.raises(ValueError):
        AgentExecution(current_state=state)


@pytest.mark.unit
def test_create_automation_goal() -> None:
    goal = AgentGoal(
        project_id=uuid4(),
        website_id=uuid4(),
        requested_by=uuid4(),
        original_request="Perform technical SEO audit",
        intent_type="technical_audit",
        structured_objective={"task": "audit"},
        user_constraints={"max_pages": 100},
        acceptance_criteria=["Generate audit findings"],
    )

    assert goal.intent_type == "technical_audit"
    assert goal.user_constraints["max_pages"] == 100


@pytest.mark.unit
def test_execution_defaults() -> None:
    table = AgentExecution.__table__

    assert table.c.current_state.default.arg == "CREATED"
    assert table.c.state_version.default.arg == 1
    assert table.c.cancellation_requested.default.arg is False


@pytest.mark.unit
def test_execution_nullable_fields() -> None:
    table = AgentExecution.__table__

    assert table.c.parent_execution_id.nullable
    assert table.c.active_plan_version.nullable
    assert table.c.started_at.nullable
    assert table.c.completed_at.nullable
    assert table.c.final_outcome_reason.nullable

    assert not table.c.goal_id.nullable
    assert not table.c.project_id.nullable
    assert not table.c.website_id.nullable


@pytest.mark.unit
def test_website_project_scope_constraint() -> None:
    constraints = [
        constraint
        for constraint in Website.__table__.constraints
        if isinstance(constraint, UniqueConstraint)
    ]

    assert any(
        list(constraint.columns.keys()) == ["project_id", "id"] for constraint in constraints
    )


@pytest.mark.unit
def test_goal_website_scope_foreign_key() -> None:
    constraint = next(
        item
        for item in AgentGoal.__table__.constraints
        if isinstance(item, ForeignKeyConstraint) and item.name == "fk_agent_goals_website_scope"
    )

    assert constraint.column_keys == [
        "project_id",
        "website_id",
    ]

    assert [element.target_fullname for element in constraint.elements] == [
        "websites.project_id",
        "websites.id",
    ]


@pytest.mark.unit
def test_execution_goal_scope_foreign_key() -> None:
    constraint = next(
        item
        for item in AgentExecution.__table__.constraints
        if isinstance(item, ForeignKeyConstraint) and item.name == "fk_agent_executions_goal_scope"
    )

    assert constraint.column_keys == [
        "project_id",
        "website_id",
        "goal_id",
    ]

    assert [element.target_fullname for element in constraint.elements] == [
        "agent_goals.project_id",
        "agent_goals.website_id",
        "agent_goals.id",
    ]


@pytest.mark.unit
def test_parent_execution_scope() -> None:
    constraint = next(
        item
        for item in AgentExecution.__table__.constraints
        if isinstance(item, ForeignKeyConstraint)
        and item.name == "fk_agent_executions_parent_scope"
    )

    assert constraint.column_keys == [
        "project_id",
        "website_id",
        "parent_execution_id",
    ]


@pytest.mark.unit
def test_postgresql_goal_schema() -> None:
    ddl = str(CreateTable(AgentGoal.__table__).compile(dialect=postgresql.dialect()))

    assert "JSONB" in ddl
    assert "FOREIGN KEY" in ddl


@pytest.mark.unit
def test_postgresql_execution_schema() -> None:
    ddl = str(CreateTable(AgentExecution.__table__).compile(dialect=postgresql.dialect()))

    assert "FOREIGN KEY" in ddl
    assert "CHECK" in ddl
    assert "current_state" in ddl
    assert "state_version" in ddl
    assert "policy_version" in ddl
