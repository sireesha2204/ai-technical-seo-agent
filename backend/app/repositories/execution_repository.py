"""Scoped agent execution snapshot repository."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.exceptions import DomainError, ScopeMismatchError
from app.domain.execution_state import ExecutionState
from app.domain.repository_contracts import ExecutionRepository
from app.domain.scope import ExecutionScope
from app.domain.workflow_guards import (
    ExecutionSnapshot,
    validate_state_version,
)
from app.models.execution import AgentExecution


class InvalidStoredExecutionError(DomainError):
    """Raised for unsupported persisted execution data."""

    code = "INVALID_STORED_EXECUTION"


UNSUPPORTED_READ_ONLY_STATES = frozenset(
    {
        ExecutionState.AWAITING_APPROVAL,
        ExecutionState.PREPARING_MODIFICATION,
        ExecutionState.MODIFYING,
        ExecutionState.RECOVERING,
    }
)


class SqlAlchemyExecutionRepository(ExecutionRepository):
    """Retrieve trusted and scoped read-only execution snapshots."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_read_only_snapshot(
        self,
        scope: ExecutionScope,
    ) -> ExecutionSnapshot | None:
        if not isinstance(scope, ExecutionScope):
            raise ScopeMismatchError()

        statement = select(
            AgentExecution.id,
            AgentExecution.project_id,
            AgentExecution.website_id,
            AgentExecution.current_state,
            AgentExecution.state_version,
            AgentExecution.execution_mode,
        ).where(
            AgentExecution.id == scope.execution_id,
            AgentExecution.project_id == scope.project_id,
            AgentExecution.website_id == scope.website_id,
        )

        with self._session.no_autoflush:
            row = self._session.execute(statement).one_or_none()

        if row is None:
            return None

        if (
            row.id != scope.execution_id
            or row.project_id != scope.project_id
            or row.website_id != scope.website_id
        ):
            raise ScopeMismatchError()

        if row.execution_mode != "read_only":
            raise InvalidStoredExecutionError("Unsupported execution mode.")

        try:
            state = ExecutionState(row.current_state)
        except ValueError:
            raise InvalidStoredExecutionError("Invalid persisted execution state.") from None

        if state in UNSUPPORTED_READ_ONLY_STATES:
            raise InvalidStoredExecutionError("State is unsupported in read-only execution.")

        validate_state_version(row.state_version)

        return ExecutionSnapshot(
            scope=scope,
            state=state,
            state_version=row.state_version,
        )
