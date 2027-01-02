"""Workflow state classification."""

from app.domain.execution_state import ExecutionState

INITIAL_STATES = frozenset(
    {
        ExecutionState.CREATED,
    }
)

ACTIVE_STATES = frozenset(
    {
        ExecutionState.VALIDATING,
        ExecutionState.PLANNING,
        ExecutionState.RUNNING,
        ExecutionState.INVESTIGATING,
        ExecutionState.PREPARING_MODIFICATION,
        ExecutionState.MODIFYING,
        ExecutionState.VERIFYING,
        ExecutionState.RECOVERING,
        ExecutionState.REPORTING,
    }
)

WAITING_STATES = frozenset(
    {
        ExecutionState.AWAITING_USER_INPUT,
        ExecutionState.AWAITING_APPROVAL,
    }
)

TERMINAL_STATES = frozenset(
    {
        ExecutionState.COMPLETED,
        ExecutionState.PARTIALLY_COMPLETED,
        ExecutionState.BLOCKED,
        ExecutionState.FAILED,
        ExecutionState.CANCELLED,
        ExecutionState.ESCALATED,
    }
)

MODIFICATION_STATES = frozenset(
    {
        ExecutionState.AWAITING_APPROVAL,
        ExecutionState.PREPARING_MODIFICATION,
        ExecutionState.MODIFYING,
        ExecutionState.RECOVERING,
    }
)


def is_terminal(state: ExecutionState) -> bool:
    """Determine whether execution has permanently ended."""
    return isinstance(state, ExecutionState) and state in TERMINAL_STATES
