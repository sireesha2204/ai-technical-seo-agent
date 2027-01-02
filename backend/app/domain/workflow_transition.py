"""Read-only workflow transition definitions."""

from app.domain.exceptions import DomainError
from app.domain.execution_state import ExecutionState as State
from app.domain.workflow_categories import (
    MODIFICATION_STATES,
    TERMINAL_STATES,
)
from app.domain.workflow_event import WorkflowEvent as Event


class InvalidWorkflowTransitionError(DomainError):
    """Requested transition is not permitted."""

    code = "INVALID_WORKFLOW_TRANSITION"


READ_ONLY_TRANSITIONS = frozenset(
    {
        (State.CREATED, Event.EXECUTION_CREATED, State.VALIDATING),
        (State.VALIDATING, Event.VALIDATION_PASSED, State.PLANNING),
        (State.VALIDATING, Event.USER_INPUT_REQUIRED, State.AWAITING_USER_INPUT),
        (State.VALIDATING, Event.VALIDATION_FAILED, State.BLOCKED),
        (State.VALIDATING, Event.VALIDATION_FAILED, State.FAILED),
        (State.PLANNING, Event.PLAN_VALIDATED, State.RUNNING),
        (State.PLANNING, Event.USER_INPUT_REQUIRED, State.AWAITING_USER_INPUT),
        (State.PLANNING, Event.VALIDATION_FAILED, State.BLOCKED),
        (State.PLANNING, Event.VALIDATION_FAILED, State.FAILED),
        (State.RUNNING, Event.OPERATION_COMPLETED, State.RUNNING),
        (State.RUNNING, Event.INVESTIGATION_REQUIRED, State.INVESTIGATING),
        (State.RUNNING, Event.REPLAN_REQUIRED, State.PLANNING),
        (State.RUNNING, Event.USER_INPUT_REQUIRED, State.AWAITING_USER_INPUT),
        (State.RUNNING, Event.OPERATION_COMPLETED, State.VERIFYING),
        (State.RUNNING, Event.OPERATION_COMPLETED, State.REPORTING),
        (State.INVESTIGATING, Event.OPERATION_COMPLETED, State.RUNNING),
        (State.INVESTIGATING, Event.REPLAN_REQUIRED, State.PLANNING),
        (State.INVESTIGATING, Event.USER_INPUT_REQUIRED, State.AWAITING_USER_INPUT),
        (State.INVESTIGATING, Event.OPERATION_COMPLETED, State.VERIFYING),
        (State.INVESTIGATING, Event.OPERATION_COMPLETED, State.REPORTING),
        (
            State.AWAITING_USER_INPUT,
            Event.USER_INPUT_RECEIVED,
            State.VALIDATING,
        ),
        (State.VERIFYING, Event.VERIFICATION_PASSED, State.REPORTING),
        (State.VERIFYING, Event.VERIFICATION_FAILED, State.REPORTING),
        (State.VERIFYING, Event.INVESTIGATION_REQUIRED, State.INVESTIGATING),
        (State.VERIFYING, Event.REPLAN_REQUIRED, State.PLANNING),
        (State.REPORTING, Event.EXECUTION_FINALIZED, State.COMPLETED),
        (State.REPORTING, Event.EXECUTION_FINALIZED, State.PARTIALLY_COMPLETED),
        (State.REPORTING, Event.EXECUTION_FINALIZED, State.BLOCKED),
        (State.REPORTING, Event.EXECUTION_FINALIZED, State.FAILED),
        (State.REPORTING, Event.EXECUTION_FINALIZED, State.CANCELLED),
        (State.REPORTING, Event.EXECUTION_FINALIZED, State.ESCALATED),
    }
)


# Interruption transitions require the domain coordinator safety guards.
READ_ONLY_TRANSITIONS = READ_ONLY_TRANSITIONS.union(
    (state, event, State.REPORTING)
    for state in State
    if state not in TERMINAL_STATES
    and state not in MODIFICATION_STATES
    and state is not State.REPORTING
    for event in (
        Event.CANCELLATION_REQUESTED,
        Event.AUTHORIZATION_REVOKED,
        Event.BUDGET_EXHAUSTED,
    )
)


def validate_read_only_transition(
    current: State,
    event: Event,
    target: State,
) -> None:
    """Validate transition structure without executing operations."""

    if not isinstance(current, State) or not isinstance(target, State):
        raise InvalidWorkflowTransitionError("Invalid execution state.")

    if not isinstance(event, Event):
        raise InvalidWorkflowTransitionError("Invalid workflow event.")

    if current in TERMINAL_STATES:
        raise InvalidWorkflowTransitionError("Terminal executions cannot resume.")

    if current in MODIFICATION_STATES or target in MODIFICATION_STATES:
        raise InvalidWorkflowTransitionError(
            "Modification workflow is prohibited in read-only mode."
        )

    if (current, event, target) not in READ_ONLY_TRANSITIONS:
        raise InvalidWorkflowTransitionError("Requested workflow transition is not permitted.")
