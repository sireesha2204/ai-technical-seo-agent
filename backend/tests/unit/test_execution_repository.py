"""Agent execution repository unit tests."""

from types import SimpleNamespace
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from sqlalchemy.orm import Session

from app.domain.exceptions import ScopeMismatchError
from app.domain.execution_state import ExecutionState
from app.domain.scope import ExecutionScope
from app.domain.workflow_guards import WorkflowGuardError
from app.repositories.execution_repository import (
    InvalidStoredExecutionError,
    SqlAlchemyExecutionRepository,
)

pytestmark = pytest.mark.unit


@pytest.fixture
def scope() -> ExecutionScope:
    return ExecutionScope(
        project_id=uuid4(),
        website_id=uuid4(),
        execution_id=uuid4(),
    )


@pytest.fixture
def record(scope: ExecutionScope) -> SimpleNamespace:
    return SimpleNamespace(
        id=scope.execution_id,
        project_id=scope.project_id,
        website_id=scope.website_id,
        current_state="RUNNING",
        state_version=3,
        execution_mode="read_only",
    )


@pytest.fixture
def session(record: SimpleNamespace) -> MagicMock:
    mock = MagicMock(spec=Session)
    mock.execute.return_value.one_or_none.return_value = record
    return mock


def test_execution_snapshot_mapping(
    scope: ExecutionScope,
    session: MagicMock,
) -> None:
    repository = SqlAlchemyExecutionRepository(session)

    snapshot = repository.get_read_only_snapshot(scope)

    assert snapshot is not None
    assert snapshot.scope == scope
    assert snapshot.state is ExecutionState.RUNNING
    assert snapshot.state_version == 3

    statement = session.execute.call_args.args[0]
    parameters = statement.compile().params

    assert scope.execution_id in parameters.values()
    assert scope.project_id in parameters.values()
    assert scope.website_id in parameters.values()

    session.commit.assert_not_called()
    session.flush.assert_not_called()


def test_missing_execution(
    scope: ExecutionScope,
    session: MagicMock,
) -> None:
    session.execute.return_value.one_or_none.return_value = None

    repository = SqlAlchemyExecutionRepository(session)

    assert repository.get_read_only_snapshot(scope) is None


@pytest.mark.parametrize(
    "field",
    ["id", "project_id", "website_id"],
)
def test_execution_scope_mismatch(
    field: str,
    scope: ExecutionScope,
    record: SimpleNamespace,
    session: MagicMock,
) -> None:
    setattr(record, field, uuid4())

    repository = SqlAlchemyExecutionRepository(session)

    with pytest.raises(ScopeMismatchError):
        repository.get_read_only_snapshot(scope)


@pytest.mark.parametrize(
    "mode",
    ["modify", "autonomous", "unknown"],
)
def test_execution_mode_rejected(
    mode: str,
    scope: ExecutionScope,
    record: SimpleNamespace,
    session: MagicMock,
) -> None:
    record.execution_mode = mode

    repository = SqlAlchemyExecutionRepository(session)

    with pytest.raises(InvalidStoredExecutionError):
        repository.get_read_only_snapshot(scope)


def test_invalid_execution_state(
    scope: ExecutionScope,
    record: SimpleNamespace,
    session: MagicMock,
) -> None:
    record.current_state = "UNKNOWN_STATE"

    repository = SqlAlchemyExecutionRepository(session)

    with pytest.raises(InvalidStoredExecutionError):
        repository.get_read_only_snapshot(scope)


@pytest.mark.parametrize(
    "state",
    [
        "AWAITING_APPROVAL",
        "PREPARING_MODIFICATION",
        "MODIFYING",
        "RECOVERING",
    ],
)
def test_unsupported_read_only_state(
    state: str,
    scope: ExecutionScope,
    record: SimpleNamespace,
    session: MagicMock,
) -> None:
    record.current_state = state

    repository = SqlAlchemyExecutionRepository(session)

    with pytest.raises(InvalidStoredExecutionError):
        repository.get_read_only_snapshot(scope)


@pytest.mark.parametrize(
    "version",
    [0, -1, True, "1", 2147483648],
)
def test_invalid_state_version(
    version: object,
    scope: ExecutionScope,
    record: SimpleNamespace,
    session: MagicMock,
) -> None:
    record.state_version = version

    repository = SqlAlchemyExecutionRepository(session)

    with pytest.raises(WorkflowGuardError):
        repository.get_read_only_snapshot(scope)


def test_invalid_execution_scope(
    session: MagicMock,
) -> None:
    repository = SqlAlchemyExecutionRepository(session)

    with pytest.raises(ScopeMismatchError):
        repository.get_read_only_snapshot(None)

    session.execute.assert_not_called()


@pytest.mark.parametrize(
    "state",
    [
        ExecutionState.CREATED,
        ExecutionState.COMPLETED,
        ExecutionState.FAILED,
        ExecutionState.CANCELLED,
    ],
)
def test_valid_lifecycle_state_preserved(
    state: ExecutionState,
    scope: ExecutionScope,
    record: SimpleNamespace,
    session: MagicMock,
) -> None:
    record.current_state = state.value

    repository = SqlAlchemyExecutionRepository(session)

    snapshot = repository.get_read_only_snapshot(scope)

    assert snapshot is not None
    assert snapshot.state is state
