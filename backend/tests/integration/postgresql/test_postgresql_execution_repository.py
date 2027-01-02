"""PostgreSQL agent execution repository tests."""

from uuid import uuid4

import pytest
from sqlalchemy.engine import Connection
from sqlalchemy.orm import Session

from app.domain.execution_state import ExecutionState
from app.domain.scope import ExecutionScope
from app.models.execution import AgentExecution, AgentGoal
from app.models.project import Project
from app.models.user import User
from app.models.website import Website
from app.repositories.execution_repository import (
    InvalidStoredExecutionError,
    SqlAlchemyExecutionRepository,
)

pytestmark = pytest.mark.integration


@pytest.fixture
def execution_records(
    db_connection: Connection,
) -> dict[str, ExecutionScope]:
    user_id = uuid4()
    project_id = uuid4()
    website_id = uuid4()
    goal_id = uuid4()

    db_connection.execute(
        User.__table__.insert().values(
            id=user_id,
            email=f"execution-{user_id}@example.invalid",
            full_name="Execution Test User",
            status="active",
        )
    )

    db_connection.execute(
        Project.__table__.insert().values(
            id=project_id,
            project_name="Execution Repository Test",
            description="Temporary PostgreSQL integration test",
            owner_user_id=user_id,
            status="active",
        )
    )

    db_connection.execute(
        Website.__table__.insert().values(
            id=website_id,
            project_id=project_id,
            website_name="Execution Test Website",
            base_url="https://example.com/",
            normalized_origin="https://example.com",
            environment="DEVELOPMENT",
            status="active",
            verification_status="verified",
            created_by=user_id,
        )
    )

    db_connection.execute(
        AgentGoal.__table__.insert().values(
            id=goal_id,
            project_id=project_id,
            website_id=website_id,
            requested_by=user_id,
            original_request="Synthetic technical SEO audit",
            intent_type="technical_audit",
            structured_objective={},
            user_constraints={},
            acceptance_criteria=[],
        )
    )

    records = {}

    for label, mode, state, version in (
        ("valid", "read_only", "RUNNING", 3),
        ("invalid_mode", "modify", "CREATED", 1),
        ("invalid_state", "read_only", "MODIFYING", 2),
        ("terminal", "read_only", "COMPLETED", 8),
    ):
        execution_id = uuid4()

        db_connection.execute(
            AgentExecution.__table__.insert().values(
                id=execution_id,
                project_id=project_id,
                website_id=website_id,
                goal_id=goal_id,
                initiated_by=user_id,
                service_identity_reference="synthetic-test",
                current_state=state,
                state_version=version,
                execution_mode=mode,
                policy_version=1,
            )
        )

        records[label] = ExecutionScope(
            project_id=project_id,
            website_id=website_id,
            execution_id=execution_id,
        )

    return records


def test_retrieve_execution_snapshot(
    db_connection: Connection,
    execution_records: dict[str, ExecutionScope],
) -> None:
    scope = execution_records["valid"]

    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyExecutionRepository(session)

        snapshot = repository.get_read_only_snapshot(scope)

        assert snapshot is not None
        assert snapshot.scope == scope
        assert snapshot.state is ExecutionState.RUNNING
        assert snapshot.state_version == 3


def test_cross_project_execution_lookup(
    db_connection: Connection,
    execution_records: dict[str, ExecutionScope],
) -> None:
    scope = execution_records["valid"]

    wrong_scope = ExecutionScope(
        project_id=uuid4(),
        website_id=scope.website_id,
        execution_id=scope.execution_id,
    )

    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyExecutionRepository(session)

        assert repository.get_read_only_snapshot(wrong_scope) is None


def test_cross_website_execution_lookup(
    db_connection: Connection,
    execution_records: dict[str, ExecutionScope],
) -> None:
    scope = execution_records["valid"]

    wrong_scope = ExecutionScope(
        project_id=scope.project_id,
        website_id=uuid4(),
        execution_id=scope.execution_id,
    )

    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyExecutionRepository(session)

        assert repository.get_read_only_snapshot(wrong_scope) is None


def test_unknown_execution_lookup(
    db_connection: Connection,
    execution_records: dict[str, ExecutionScope],
) -> None:
    scope = execution_records["valid"]

    unknown_scope = ExecutionScope(
        project_id=scope.project_id,
        website_id=scope.website_id,
        execution_id=uuid4(),
    )

    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyExecutionRepository(session)

        assert repository.get_read_only_snapshot(unknown_scope) is None


def test_unsupported_execution_mode(
    db_connection: Connection,
    execution_records: dict[str, ExecutionScope],
) -> None:
    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyExecutionRepository(session)

        with pytest.raises(
            InvalidStoredExecutionError,
            match="Unsupported execution mode",
        ):
            repository.get_read_only_snapshot(execution_records["invalid_mode"])


def test_unsupported_modification_state(
    db_connection: Connection,
    execution_records: dict[str, ExecutionScope],
) -> None:
    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyExecutionRepository(session)

        with pytest.raises(
            InvalidStoredExecutionError,
            match="State is unsupported",
        ):
            repository.get_read_only_snapshot(execution_records["invalid_state"])


def test_terminal_execution_snapshot(
    db_connection: Connection,
    execution_records: dict[str, ExecutionScope],
) -> None:
    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyExecutionRepository(session)

        snapshot = repository.get_read_only_snapshot(execution_records["terminal"])

        assert snapshot is not None
        assert snapshot.state is ExecutionState.COMPLETED
        assert snapshot.state_version == 8
