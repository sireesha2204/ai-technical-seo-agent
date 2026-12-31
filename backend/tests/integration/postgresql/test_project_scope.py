"""Verify database-level project relationship isolation."""

from dataclasses import dataclass
from uuid import UUID, uuid4

import pytest
from sqlalchemy import select
from sqlalchemy.engine import Connection
from sqlalchemy.exc import IntegrityError
from sqlalchemy.sql.dml import Insert

from app.models.execution import AgentExecution, AgentGoal
from app.models.project import Project
from app.models.user import User
from app.models.website import Website
from app.models.website_access import (
    WebsiteAuthorization,
    WebsiteConfiguration,
)

pytestmark = pytest.mark.integration

users = User.__table__
projects = Project.__table__
websites = Website.__table__
goals = AgentGoal.__table__
executions = AgentExecution.__table__
authorizations = WebsiteAuthorization.__table__
configurations = WebsiteConfiguration.__table__


@dataclass(frozen=True)
class Scope:
    user_id: UUID
    project_id: UUID
    website_id: UUID
    goal_id: UUID


def goal_insert(
    scope: Scope,
    website_id: UUID,
    goal_id: UUID,
) -> Insert:
    return goals.insert().values(
        id=goal_id,
        project_id=scope.project_id,
        website_id=website_id,
        requested_by=scope.user_id,
        original_request="Synthetic database test",
        intent_type="technical_audit",
        structured_objective={},
        user_constraints={},
        acceptance_criteria=[],
    )


def create_scope(connection: Connection) -> Scope:
    scope = Scope(
        user_id=uuid4(),
        project_id=uuid4(),
        website_id=uuid4(),
        goal_id=uuid4(),
    )

    origin = f"https://{scope.website_id}.example.invalid"

    connection.execute(
        users.insert().values(
            id=scope.user_id,
            email=f"{scope.user_id}@example.invalid",
            full_name="Scope Test User",
        )
    )

    connection.execute(
        projects.insert().values(
            id=scope.project_id,
            project_name="Scope Test Project",
            description="Temporary database test",
            owner_user_id=scope.user_id,
            status="active",
        )
    )

    connection.execute(
        websites.insert().values(
            id=scope.website_id,
            project_id=scope.project_id,
            website_name="Scope Test Website",
            base_url=origin,
            normalized_origin=origin,
            environment="DEVELOPMENT",
            created_by=scope.user_id,
        )
    )

    connection.execute(goal_insert(scope, scope.website_id, scope.goal_id))

    return scope


@pytest.fixture
def scopes(
    db_connection: Connection,
) -> tuple[Scope, Scope]:
    return (
        create_scope(db_connection),
        create_scope(db_connection),
    )


def assert_scope_rejected(
    connection: Connection,
    statement: Insert,
    constraint: str,
) -> None:
    with pytest.raises(IntegrityError) as error, connection.begin_nested():
        connection.execute(statement)

    assert error.value.orig.sqlstate == "23503"
    assert error.value.orig.diag.constraint_name == constraint


def authorization_insert(
    scope: Scope,
    website_id: UUID,
) -> Insert:
    return authorizations.insert().values(
        id=uuid4(),
        project_id=scope.project_id,
        website_id=website_id,
        authorization_method="synthetic_test",
        authorized_scope={},
        allowed_operations=["read"],
        evidence_reference="synthetic-test-evidence",
        authorization_status="pending",
    )


def configuration_insert(
    scope: Scope,
    website_id: UUID,
) -> Insert:
    return configurations.insert().values(
        id=uuid4(),
        project_id=scope.project_id,
        website_id=website_id,
        configuration_version=1,
        crawl_max_pages=10,
        crawl_max_depth=1,
        request_timeout_seconds=5,
        requests_per_second=1,
        respect_robots_txt=True,
        allowed_resource_origins=[],
        execution_mode="read_only",
        configuration_data={},
        created_by=scope.user_id,
    )


def execution_insert(
    scope: Scope,
    goal_id: UUID,
    execution_id: UUID,
    parent_id: UUID | None = None,
) -> Insert:
    return executions.insert().values(
        id=execution_id,
        project_id=scope.project_id,
        website_id=scope.website_id,
        goal_id=goal_id,
        initiated_by=scope.user_id,
        service_identity_reference="synthetic-test",
        parent_execution_id=parent_id,
        execution_mode="read_only",
        policy_version=1,
    )


def test_same_project_relationships_allowed(
    db_connection: Connection,
    scopes: tuple[Scope, Scope],
) -> None:
    first, _ = scopes
    execution_id = uuid4()

    db_connection.execute(authorization_insert(first, first.website_id))

    db_connection.execute(configuration_insert(first, first.website_id))

    db_connection.execute(execution_insert(first, first.goal_id, execution_id))

    assert (
        db_connection.execute(
            select(executions.c.id).where(executions.c.id == execution_id)
        ).scalar_one()
        == execution_id
    )


def test_cross_project_goal_rejected(
    db_connection: Connection,
    scopes: tuple[Scope, Scope],
) -> None:
    first, second = scopes

    assert_scope_rejected(
        db_connection,
        goal_insert(first, second.website_id, uuid4()),
        "fk_agent_goals_website_scope",
    )


def test_cross_project_authorization_rejected(
    db_connection: Connection,
    scopes: tuple[Scope, Scope],
) -> None:
    first, second = scopes

    assert_scope_rejected(
        db_connection,
        authorization_insert(first, second.website_id),
        "fk_website_authorizations_scope",
    )


def test_cross_project_configuration_rejected(
    db_connection: Connection,
    scopes: tuple[Scope, Scope],
) -> None:
    first, second = scopes

    assert_scope_rejected(
        db_connection,
        configuration_insert(first, second.website_id),
        "fk_website_configurations_scope",
    )


def test_cross_project_execution_goal_rejected(
    db_connection: Connection,
    scopes: tuple[Scope, Scope],
) -> None:
    first, second = scopes

    assert_scope_rejected(
        db_connection,
        execution_insert(first, second.goal_id, uuid4()),
        "fk_agent_executions_goal_scope",
    )


def test_cross_project_parent_execution_rejected(
    db_connection: Connection,
    scopes: tuple[Scope, Scope],
) -> None:
    first, second = scopes
    parent_id = uuid4()

    db_connection.execute(execution_insert(first, first.goal_id, parent_id))

    assert_scope_rejected(
        db_connection,
        execution_insert(
            second,
            second.goal_id,
            uuid4(),
            parent_id,
        ),
        "fk_agent_executions_parent_scope",
    )
