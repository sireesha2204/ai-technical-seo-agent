"""Read-only workflow interruption, retry and replanning policies."""

from dataclasses import dataclass
from enum import StrEnum

from app.domain.execution_state import ExecutionState as State
from app.domain.workflow_categories import (
    MODIFICATION_STATES,
    TERMINAL_STATES,
)
from app.domain.workflow_event import WorkflowEvent as Event
from app.domain.workflow_guards import WorkflowGuardError

MAX_TRANSIENT_RETRIES = 2
MAX_REPLANNING_ATTEMPTS = 3

INTERRUPTION_EVENTS = frozenset(
    {
        Event.CANCELLATION_REQUESTED,
        Event.AUTHORIZATION_REVOKED,
        Event.BUDGET_EXHAUSTED,
    }
)


class RetryCause(StrEnum):
    """Classified operation failure causes."""

    TEMPORARY_NETWORK_FAILURE = "temporary_network_failure"
    SERVICE_UNAVAILABLE = "service_unavailable"
    RATE_LIMITED = "rate_limited"
    TEMPORARY_PROVIDER_FAILURE = "temporary_provider_failure"
    INVALID_AUTHORIZATION = "invalid_authorization"
    UNSUPPORTED_OPERATION = "unsupported_operation"
    PROHIBITED_DESTINATION = "prohibited_destination"
    INVALID_APPROVAL = "invalid_approval"


class ReplanCause(StrEnum):
    """Supported reasons for updating an execution plan."""

    NEW_EVIDENCE = "new_evidence"
    TOOL_UNAVAILABLE = "tool_unavailable"
    CONTRADICTORY_EVIDENCE = "contradictory_evidence"
    DEPENDENCY_FAILURE = "dependency_failure"
    JUSTIFIED_ALTERNATIVE = "justified_alternative"


RETRYABLE_CAUSES = frozenset(
    {
        RetryCause.TEMPORARY_NETWORK_FAILURE,
        RetryCause.SERVICE_UNAVAILABLE,
        RetryCause.RATE_LIMITED,
        RetryCause.TEMPORARY_PROVIDER_FAILURE,
    }
)


@dataclass(frozen=True, slots=True)
class InterruptionPlan:
    """Recommended response to an execution interruption."""

    event: Event
    allow_new_operations: bool
    wait_for_operations: bool
    recommended_outcome: State | None


def evaluate_read_only_interruption(
    state: State,
    event: Event,
    *,
    has_in_flight_operations: bool,
    has_useful_results: bool,
) -> InterruptionPlan:
    """Recommend a safe read-only interruption response."""

    if not isinstance(state, State):
        raise WorkflowGuardError("Invalid execution state.")

    if state in TERMINAL_STATES:
        raise WorkflowGuardError("Execution has already terminated.")

    if state in MODIFICATION_STATES:
        raise WorkflowGuardError("Modification reconciliation is required.")

    if not isinstance(event, Event) or event not in INTERRUPTION_EVENTS:
        raise WorkflowGuardError("Unsupported interruption event.")

    if not isinstance(has_in_flight_operations, bool) or not isinstance(has_useful_results, bool):
        raise WorkflowGuardError("Invalid interruption context.")

    if has_in_flight_operations:
        return InterruptionPlan(
            event=event,
            allow_new_operations=False,
            wait_for_operations=True,
            recommended_outcome=None,
        )

    if event is Event.CANCELLATION_REQUESTED:
        outcome = State.CANCELLED
    elif event is Event.AUTHORIZATION_REVOKED:
        outcome = State.BLOCKED
    elif has_useful_results:
        outcome = State.PARTIALLY_COMPLETED
    else:
        outcome = State.FAILED

    return InterruptionPlan(
        event=event,
        allow_new_operations=False,
        wait_for_operations=False,
        recommended_outcome=outcome,
    )


def _attempt_allowed(
    used: int,
    maximum: int,
    interruption_pending: bool,
    resources_available: bool,
) -> bool:
    """Evaluate bounded attempts and safety conditions."""

    return (
        isinstance(used, int)
        and not isinstance(used, bool)
        and 0 <= used < maximum
        and interruption_pending is False
        and resources_available is True
    )


def can_retry_read_only(
    cause: RetryCause,
    retries_used: int,
    *,
    interruption_pending: bool,
    resources_available: bool,
) -> bool:
    """Determine whether another read-only retry is eligible."""

    return (
        isinstance(cause, RetryCause)
        and cause in RETRYABLE_CAUSES
        and _attempt_allowed(
            retries_used,
            MAX_TRANSIENT_RETRIES,
            interruption_pending,
            resources_available,
        )
    )


def can_replan_read_only(
    cause: ReplanCause,
    attempts_used: int,
    *,
    interruption_pending: bool,
    resources_available: bool,
) -> bool:
    """Determine whether another bounded replan is eligible."""

    return isinstance(cause, ReplanCause) and _attempt_allowed(
        attempts_used,
        MAX_REPLANNING_ATTEMPTS,
        interruption_pending,
        resources_available,
    )
