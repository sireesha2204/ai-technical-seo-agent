"""Verify skill and tool execution persistence contracts."""

from uuid import uuid4

import pytest
from sqlalchemy import ForeignKeyConstraint, UniqueConstraint
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from app.models import PlanStep, SkillExecution, ToolExecution


@pytest.mark.unit
def test_create_skill_execution() -> None:
    skill = SkillExecution(
        project_id=uuid4(),
        execution_id=uuid4(),
        skill_code="INDEXABILITY_AUDIT",
        skill_version="1.0.0",
        operation_status="running",
        input_summary={"page_count": 10},
        result_summary={},
    )

    assert skill.skill_code == "INDEXABILITY_AUDIT"
    assert skill.skill_version == "1.0.0"
    assert skill.input_summary["page_count"] == 10


@pytest.mark.unit
def test_create_tool_execution() -> None:
    tool = ToolExecution(
        project_id=uuid4(),
        execution_id=uuid4(),
        skill_execution_id=uuid4(),
        tool_code="HTTP_CLIENT",
        tool_version="1.0.0",
        operation_key="example-operation-key",
        operation_status="completed",
        sanitized_arguments={"url": "https://example.com"},
        result_summary={"http_status": 200},
        resource_usage={"response_time_ms": 150},
    )

    assert tool.tool_code == "HTTP_CLIENT"
    assert tool.result_summary["http_status"] == 200
    assert tool.resource_usage["response_time_ms"] == 150


@pytest.mark.unit
def test_optional_skill_fields() -> None:
    table = SkillExecution.__table__

    assert table.c.plan_step_id.nullable
    assert table.c.error_details.nullable
    assert table.c.completed_at.nullable


@pytest.mark.unit
def test_optional_tool_fields() -> None:
    table = ToolExecution.__table__

    assert table.c.skill_execution_id.nullable
    assert table.c.error_details.nullable
    assert table.c.completed_at.nullable


@pytest.mark.unit
def test_plan_step_scope_unique_constraint() -> None:
    assert any(
        isinstance(item, UniqueConstraint) and list(item.columns.keys()) == ["project_id", "id"]
        for item in PlanStep.__table__.constraints
    )


@pytest.mark.unit
def test_skill_execution_project_scope() -> None:
    constraint = next(
        item
        for item in SkillExecution.__table__.constraints
        if isinstance(item, ForeignKeyConstraint)
        and item.name == "fk_skill_executions_execution_scope"
    )

    assert constraint.column_keys == [
        "project_id",
        "execution_id",
    ]


@pytest.mark.unit
def test_skill_plan_step_scope() -> None:
    constraint = next(
        item
        for item in SkillExecution.__table__.constraints
        if isinstance(item, ForeignKeyConstraint) and item.name == "fk_skill_executions_step_scope"
    )

    assert constraint.column_keys == [
        "project_id",
        "plan_step_id",
    ]


@pytest.mark.unit
def test_tool_skill_execution_scope() -> None:
    constraint = next(
        item
        for item in ToolExecution.__table__.constraints
        if isinstance(item, ForeignKeyConstraint) and item.name == "fk_tool_executions_skill_scope"
    )

    assert constraint.column_keys == [
        "project_id",
        "execution_id",
        "skill_execution_id",
    ]

    assert [element.target_fullname for element in constraint.elements] == [
        "skill_executions.project_id",
        "skill_executions.execution_id",
        "skill_executions.id",
    ]


@pytest.mark.unit
def test_operation_key_uniqueness() -> None:
    assert any(
        isinstance(item, UniqueConstraint)
        and list(item.columns.keys()) == ["execution_id", "operation_key"]
        for item in ToolExecution.__table__.constraints
    )


@pytest.mark.unit
def test_postgresql_skill_execution_schema() -> None:
    ddl = str(CreateTable(SkillExecution.__table__).compile(dialect=postgresql.dialect()))

    assert "JSONB" in ddl
    assert "FOREIGN KEY" in ddl
    assert "CHECK" in ddl


@pytest.mark.unit
def test_postgresql_tool_execution_schema() -> None:
    ddl = str(CreateTable(ToolExecution.__table__).compile(dialect=postgresql.dialect()))

    assert "JSONB" in ddl
    assert "FOREIGN KEY" in ddl
    assert "UNIQUE" in ddl
    assert "sanitized_arguments" in ddl


@pytest.mark.unit
def test_required_resource_usage() -> None:
    assert not ToolExecution.__table__.c.resource_usage.nullable
