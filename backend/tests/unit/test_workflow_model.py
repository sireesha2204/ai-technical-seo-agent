"""Verify workflow transition and checkpoint model contracts."""

from uuid import uuid4

import pytest
from sqlalchemy import ForeignKeyConstraint, UniqueConstraint
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from app.models import (
    ExecutionCheckpoint,
    ExecutionState,
    WorkflowTransition,
)


@pytest.mark.unit
def test_create_workflow_transition() -> None:
    transition = WorkflowTransition(
        project_id=uuid4(),
        execution_id=uuid4(),
        previous_state="CREATED",
        next_state="VALIDATING",
        triggering_event="validation_requested",
        state_version=2,
        transition_reason="Begin validation",
        policy_result={"outcome": "allow"},
        actor_reference="automation-worker",
    )

    assert transition.previous_state == "CREATED"
    assert transition.next_state == "VALIDATING"
    assert transition.state_version == 2


@pytest.mark.unit
def test_create_execution_checkpoint() -> None:
    checkpoint = ExecutionCheckpoint(
        project_id=uuid4(),
        execution_id=uuid4(),
        checkpoint_version=1,
        workflow_state="RUNNING",
        plan_version=1,
        checkpoint_data={
            "processed_pages": 600,
            "remaining_pages": 400,
        },
        integrity_hash="example-test-hash",
    )

    assert checkpoint.workflow_state == "RUNNING"
    assert checkpoint.checkpoint_data["processed_pages"] == 600


@pytest.mark.unit
@pytest.mark.parametrize(
    "state",
    list(ExecutionState),
)
def test_valid_workflow_states(
    state: ExecutionState,
) -> None:
    transition = WorkflowTransition(
        previous_state=state.value,
        next_state=state.value,
    )

    checkpoint = ExecutionCheckpoint(
        workflow_state=state.value,
    )

    assert transition.previous_state == state.value
    assert transition.next_state == state.value
    assert checkpoint.workflow_state == state.value


@pytest.mark.unit
@pytest.mark.parametrize(
    "state",
    ["UNKNOWN", "", "running"],
)
def test_invalid_previous_state(state: str) -> None:
    with pytest.raises(ValueError):
        WorkflowTransition(previous_state=state)


@pytest.mark.unit
@pytest.mark.parametrize(
    "state",
    ["UNKNOWN", "", "running"],
)
def test_invalid_next_state(state: str) -> None:
    with pytest.raises(ValueError):
        WorkflowTransition(next_state=state)


@pytest.mark.unit
@pytest.mark.parametrize(
    "state",
    ["UNKNOWN", "", "running"],
)
def test_invalid_checkpoint_state(state: str) -> None:
    with pytest.raises(ValueError):
        ExecutionCheckpoint(workflow_state=state)


@pytest.mark.unit
def test_transition_version_uniqueness() -> None:
    assert any(
        isinstance(item, UniqueConstraint)
        and list(item.columns.keys()) == ["execution_id", "state_version"]
        for item in WorkflowTransition.__table__.constraints
    )


@pytest.mark.unit
def test_checkpoint_version_uniqueness() -> None:
    assert any(
        isinstance(item, UniqueConstraint)
        and list(item.columns.keys()) == ["execution_id", "checkpoint_version"]
        for item in ExecutionCheckpoint.__table__.constraints
    )


@pytest.mark.unit
def test_transition_project_scope() -> None:
    constraint = next(
        item
        for item in WorkflowTransition.__table__.constraints
        if isinstance(item, ForeignKeyConstraint) and item.name == "fk_workflow_transitions_scope"
    )

    assert constraint.column_keys == [
        "project_id",
        "execution_id",
    ]

    assert [element.target_fullname for element in constraint.elements] == [
        "agent_executions.project_id",
        "agent_executions.id",
    ]


@pytest.mark.unit
def test_checkpoint_project_scope() -> None:
    constraint = next(
        item
        for item in ExecutionCheckpoint.__table__.constraints
        if isinstance(item, ForeignKeyConstraint) and item.name == "fk_execution_checkpoints_scope"
    )

    assert constraint.column_keys == [
        "project_id",
        "execution_id",
    ]

    assert [element.target_fullname for element in constraint.elements] == [
        "agent_executions.project_id",
        "agent_executions.id",
    ]


@pytest.mark.unit
def test_checkpoint_plan_reference() -> None:
    constraint = next(
        item
        for item in ExecutionCheckpoint.__table__.constraints
        if isinstance(item, ForeignKeyConstraint) and item.name == "fk_execution_checkpoints_plan"
    )

    assert constraint.column_keys == [
        "execution_id",
        "plan_version",
    ]

    assert [element.target_fullname for element in constraint.elements] == [
        "execution_plans.execution_id",
        "execution_plans.plan_version",
    ]


@pytest.mark.unit
def test_postgresql_transition_schema() -> None:
    ddl = str(CreateTable(WorkflowTransition.__table__).compile(dialect=postgresql.dialect()))

    assert "JSONB" in ddl
    assert "FOREIGN KEY" in ddl
    assert "UNIQUE" in ddl
    assert "CHECK" in ddl


@pytest.mark.unit
def test_postgresql_checkpoint_schema() -> None:
    ddl = str(CreateTable(ExecutionCheckpoint.__table__).compile(dialect=postgresql.dialect()))

    assert "JSONB" in ddl
    assert "integrity_hash" in ddl
    assert "FOREIGN KEY" in ddl
    assert "CHECK" in ddl
