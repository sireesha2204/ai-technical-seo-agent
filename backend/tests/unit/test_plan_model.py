"""Verify automation planning model contracts."""

from uuid import uuid4

import pytest
from sqlalchemy import (
    CheckConstraint,
    ForeignKeyConstraint,
    UniqueConstraint,
)
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from app.models import AgentExecution, ExecutionPlan, PlanStep


@pytest.mark.unit
def test_create_execution_plan() -> None:
    plan = ExecutionPlan(
        project_id=uuid4(),
        execution_id=uuid4(),
        plan_version=1,
        objective={"task": "technical_seo_audit"},
        plan_status="draft",
        expected_outcomes=["SEO findings"],
        resource_estimate={"max_pages": 100},
        plan_hash="example-test-hash",
    )

    assert plan.plan_version == 1
    assert plan.objective["task"] == "technical_seo_audit"
    assert plan.resource_estimate["max_pages"] == 100


@pytest.mark.unit
def test_create_plan_step() -> None:
    step = PlanStep(
        project_id=uuid4(),
        plan_id=uuid4(),
        step_number=2,
        skill_code="SITEMAP_DISCOVERY",
        operation_type="read",
        validated_input={"max_urls": 100},
        dependencies=[1],
        expected_result={"result": "discovered_urls"},
        step_status="pending",
    )

    assert step.step_number == 2
    assert step.dependencies == [1]
    assert step.skill_code == "SITEMAP_DISCOVERY"


@pytest.mark.unit
def test_execution_project_scope_unique_key() -> None:
    assert any(
        isinstance(item, UniqueConstraint) and list(item.columns.keys()) == ["project_id", "id"]
        for item in AgentExecution.__table__.constraints
    )


@pytest.mark.unit
def test_execution_plan_version_uniqueness() -> None:
    assert any(
        isinstance(item, UniqueConstraint)
        and list(item.columns.keys()) == ["execution_id", "plan_version"]
        for item in ExecutionPlan.__table__.constraints
    )


@pytest.mark.unit
def test_plan_step_number_uniqueness() -> None:
    assert any(
        isinstance(item, UniqueConstraint)
        and list(item.columns.keys()) == ["plan_id", "step_number"]
        for item in PlanStep.__table__.constraints
    )


@pytest.mark.unit
def test_execution_plan_scope_foreign_key() -> None:
    constraint = next(
        item
        for item in ExecutionPlan.__table__.constraints
        if isinstance(item, ForeignKeyConstraint)
        and item.name == "fk_execution_plans_execution_scope"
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
def test_plan_step_scope_foreign_key() -> None:
    constraint = next(
        item
        for item in PlanStep.__table__.constraints
        if isinstance(item, ForeignKeyConstraint) and item.name == "fk_plan_steps_plan_scope"
    )

    assert constraint.column_keys == [
        "project_id",
        "plan_id",
    ]

    assert [element.target_fullname for element in constraint.elements] == [
        "execution_plans.project_id",
        "execution_plans.id",
    ]


@pytest.mark.unit
def test_plan_version_constraint() -> None:
    assert any(
        isinstance(item, CheckConstraint) and "plan_version >= 1" in str(item.sqltext)
        for item in ExecutionPlan.__table__.constraints
    )


@pytest.mark.unit
def test_step_number_constraint() -> None:
    assert any(
        isinstance(item, CheckConstraint) and "step_number >= 1" in str(item.sqltext)
        for item in PlanStep.__table__.constraints
    )


@pytest.mark.unit
def test_postgresql_execution_plan_schema() -> None:
    ddl = str(CreateTable(ExecutionPlan.__table__).compile(dialect=postgresql.dialect()))

    assert "JSONB" in ddl
    assert "FOREIGN KEY" in ddl
    assert "UNIQUE" in ddl


@pytest.mark.unit
def test_postgresql_plan_step_schema() -> None:
    ddl = str(CreateTable(PlanStep.__table__).compile(dialect=postgresql.dialect()))

    assert "JSONB" in ddl
    assert "dependencies" in ddl
    assert "FOREIGN KEY" in ddl
    assert "CHECK" in ddl
