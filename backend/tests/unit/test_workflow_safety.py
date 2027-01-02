"""Verify read-only interruption and bounded execution policies."""

import pytest

from app.domain.execution_state import ExecutionState as State
from app.domain.workflow_categories import (
    MODIFICATION_STATES,
    TERMINAL_STATES,
)
from app.domain.workflow_event import WorkflowEvent as Event
from app.domain.workflow_guards import WorkflowGuardError
from app.domain.workflow_safety import (
    ReplanCause,
    RetryCause,
    can_replan_read_only,
    can_retry_read_only,
    evaluate_read_only_interruption,
)

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ("event", "useful_results", "expected"),
    [
        (Event.CANCELLATION_REQUESTED, True, State.CANCELLED),
        (Event.AUTHORIZATION_REVOKED, True, State.BLOCKED),
        (Event.BUDGET_EXHAUSTED, True, State.PARTIALLY_COMPLETED),
        (Event.BUDGET_EXHAUSTED, False, State.FAILED),
    ],
)
def test_interruption_outcome(
    event: Event,
    useful_results: bool,
    expected: State,
) -> None:
    result = evaluate_read_only_interruption(
        State.RUNNING,
        event,
        has_in_flight_operations=False,
        has_useful_results=useful_results,
    )

    assert result.allow_new_operations is False
    assert result.wait_for_operations is False
    assert result.recommended_outcome is expected


@pytest.mark.parametrize(
    "event",
    [
        Event.CANCELLATION_REQUESTED,
        Event.AUTHORIZATION_REVOKED,
        Event.BUDGET_EXHAUSTED,
    ],
)
def test_wait_for_in_flight_operations(event: Event) -> None:
    result = evaluate_read_only_interruption(
        State.RUNNING,
        event,
        has_in_flight_operations=True,
        has_useful_results=True,
    )

    assert result.allow_new_operations is False
    assert result.wait_for_operations is True
    assert result.recommended_outcome is None


@pytest.mark.parametrize("state", list(TERMINAL_STATES))
def test_terminal_execution_rejected(state: State) -> None:
    with pytest.raises(WorkflowGuardError, match="already terminated"):
        evaluate_read_only_interruption(
            state,
            Event.CANCELLATION_REQUESTED,
            has_in_flight_operations=False,
            has_useful_results=True,
        )


@pytest.mark.parametrize("state", list(MODIFICATION_STATES))
def test_modification_requires_reconciliation(state: State) -> None:
    with pytest.raises(WorkflowGuardError, match="reconciliation is required"):
        evaluate_read_only_interruption(
            state,
            Event.CANCELLATION_REQUESTED,
            has_in_flight_operations=True,
            has_useful_results=True,
        )


def test_unsupported_interruption_event() -> None:
    with pytest.raises(WorkflowGuardError, match="Unsupported"):
        evaluate_read_only_interruption(
            State.RUNNING,
            Event.APPROVAL_GRANTED,
            has_in_flight_operations=False,
            has_useful_results=True,
        )


def test_invalid_interruption_context() -> None:
    with pytest.raises(WorkflowGuardError, match="Invalid interruption"):
        evaluate_read_only_interruption(
            State.RUNNING,
            Event.BUDGET_EXHAUSTED,
            has_in_flight_operations=None,
            has_useful_results=True,
        )


@pytest.mark.parametrize(
    ("cause", "used", "interrupted", "resources", "expected"),
    [
        (RetryCause.TEMPORARY_NETWORK_FAILURE, 0, False, True, True),
        (RetryCause.SERVICE_UNAVAILABLE, 1, False, True, True),
        (RetryCause.RATE_LIMITED, 2, False, True, False),
        (RetryCause.INVALID_AUTHORIZATION, 0, False, True, False),
        (RetryCause.PROHIBITED_DESTINATION, 0, False, True, False),
        (RetryCause.TEMPORARY_PROVIDER_FAILURE, 0, True, True, False),
        (RetryCause.RATE_LIMITED, 0, False, False, False),
        (RetryCause.SERVICE_UNAVAILABLE, -1, False, True, False),
        (RetryCause.SERVICE_UNAVAILABLE, True, False, True, False),
    ],
)
def test_retry_policy(
    cause: RetryCause,
    used: int,
    interrupted: bool,
    resources: bool,
    expected: bool,
) -> None:
    assert (
        can_retry_read_only(
            cause,
            used,
            interruption_pending=interrupted,
            resources_available=resources,
        )
        is expected
    )


@pytest.mark.parametrize(
    ("cause", "used", "interrupted", "resources", "expected"),
    [
        (ReplanCause.NEW_EVIDENCE, 0, False, True, True),
        (ReplanCause.TOOL_UNAVAILABLE, 1, False, True, True),
        (ReplanCause.CONTRADICTORY_EVIDENCE, 2, False, True, True),
        (ReplanCause.DEPENDENCY_FAILURE, 3, False, True, False),
        (ReplanCause.JUSTIFIED_ALTERNATIVE, 0, True, True, False),
        (ReplanCause.NEW_EVIDENCE, 0, False, False, False),
        (ReplanCause.NEW_EVIDENCE, -1, False, True, False),
        (ReplanCause.NEW_EVIDENCE, True, False, True, False),
    ],
)
def test_replanning_policy(
    cause: ReplanCause,
    used: int,
    interrupted: bool,
    resources: bool,
    expected: bool,
) -> None:
    assert (
        can_replan_read_only(
            cause,
            used,
            interruption_pending=interrupted,
            resources_available=resources,
        )
        is expected
    )
