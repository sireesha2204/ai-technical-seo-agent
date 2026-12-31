"""Verify execution budgets and event persistence contracts."""

from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import (
    CheckConstraint,
    ForeignKeyConstraint,
    UniqueConstraint,
)
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from app.models import ExecutionBudget, ExecutionEvent


@pytest.mark.unit
def test_create_execution_budget() -> None:
    budget = ExecutionBudget(
        project_id=uuid4(),
        execution_id=uuid4(),
        resource_type="CRAWL_PAGES",
        resource_limit=Decimal("100"),
        reserved_amount=Decimal("10"),
        consumed_amount=Decimal("60"),
        resource_unit="pages",
        version=1,
    )

    assert budget.resource_limit == Decimal("100")
    assert budget.reserved_amount == Decimal("10")
    assert budget.consumed_amount == Decimal("60")


@pytest.mark.unit
def test_budget_defaults() -> None:
    table = ExecutionBudget.__table__

    assert table.c.reserved_amount.default.arg == Decimal("0")
    assert table.c.consumed_amount.default.arg == Decimal("0")
    assert table.c.version.default.arg == 1


@pytest.mark.unit
def test_budget_resource_uniqueness() -> None:
    assert any(
        isinstance(item, UniqueConstraint)
        and list(item.columns.keys()) == ["execution_id", "resource_type"]
        for item in ExecutionBudget.__table__.constraints
    )


@pytest.mark.unit
@pytest.mark.parametrize(
    "expression",
    [
        "resource_limit >= 0",
        "reserved_amount >= 0",
        "consumed_amount >= 0",
        "reserved_amount + consumed_amount <= resource_limit",
        "version >= 1",
        "resource_limit < 'Infinity'::numeric",
    ],
)
def test_budget_constraints(expression: str) -> None:
    assert any(
        isinstance(item, CheckConstraint) and expression in str(item.sqltext)
        for item in ExecutionBudget.__table__.constraints
    )


@pytest.mark.unit
def test_budget_project_scope() -> None:
    constraint = next(
        item
        for item in ExecutionBudget.__table__.constraints
        if isinstance(item, ForeignKeyConstraint) and item.name == "fk_execution_budgets_scope"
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
def test_create_execution_event() -> None:
    correlation_id = uuid4()

    event = ExecutionEvent(
        project_id=uuid4(),
        execution_id=uuid4(),
        event_type="CRAWL_STARTED",
        event_sequence=1,
        event_data={"max_pages": 100},
        correlation_id=correlation_id,
    )

    assert event.event_sequence == 1
    assert event.correlation_id == correlation_id
    assert event.event_data["max_pages"] == 100


@pytest.mark.unit
def test_event_sequence_uniqueness() -> None:
    assert any(
        isinstance(item, UniqueConstraint)
        and list(item.columns.keys()) == ["execution_id", "event_sequence"]
        for item in ExecutionEvent.__table__.constraints
    )


@pytest.mark.unit
def test_event_sequence_constraint() -> None:
    assert any(
        isinstance(item, CheckConstraint) and "event_sequence >= 1" in str(item.sqltext)
        for item in ExecutionEvent.__table__.constraints
    )


@pytest.mark.unit
def test_event_project_scope() -> None:
    constraint = next(
        item
        for item in ExecutionEvent.__table__.constraints
        if isinstance(item, ForeignKeyConstraint) and item.name == "fk_execution_events_scope"
    )

    assert constraint.column_keys == [
        "project_id",
        "execution_id",
    ]


@pytest.mark.unit
def test_postgresql_budget_schema() -> None:
    ddl = str(CreateTable(ExecutionBudget.__table__).compile(dialect=postgresql.dialect()))

    assert "NUMERIC" in ddl
    assert "FOREIGN KEY" in ddl
    assert "UNIQUE" in ddl
    assert "CHECK" in ddl


@pytest.mark.unit
def test_postgresql_execution_event_schema() -> None:
    ddl = str(CreateTable(ExecutionEvent.__table__).compile(dialect=postgresql.dialect()))

    assert "JSONB" in ddl
    assert "BIGINT" in ddl
    assert "FOREIGN KEY" in ddl
    assert "UNIQUE" in ddl
