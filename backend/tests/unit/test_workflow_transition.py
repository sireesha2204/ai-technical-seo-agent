"""Verify workflow events, categories and transition rules."""

import pytest

from app.domain.execution_state import ExecutionState as State
from app.domain.workflow_categories import (
    ACTIVE_STATES,
    INITIAL_STATES,
    MODIFICATION_STATES,
    TERMINAL_STATES,
    WAITING_STATES,
    is_terminal,
)
from app.domain.workflow_event import WorkflowEvent as Event
from app.domain.workflow_transition import (
    READ_ONLY_TRANSITIONS,
    InvalidWorkflowTransitionError,
    validate_read_only_transition,
)

pytestmark = pytest.mark.unit


def test_event_count() -> None:
    assert len(Event) == 32


def test_state_categories_complete() -> None:
    categories = (
        INITIAL_STATES,
        ACTIVE_STATES,
        WAITING_STATES,
        TERMINAL_STATES,
    )

    assert frozenset.union(*categories) == frozenset(State)
    assert sum(map(len, categories)) == len(State)


def test_no_modification_in_read_only_rules() -> None:
    for current, _, target in READ_ONLY_TRANSITIONS:
        assert current not in MODIFICATION_STATES
        assert target not in MODIFICATION_STATES


@pytest.mark.parametrize("state", list(TERMINAL_STATES))
def test_terminal_cannot_resume(state: State) -> None:
    assert is_terminal(state)

    with pytest.raises(InvalidWorkflowTransitionError):
        validate_read_only_transition(state, Event.OPERATION_STARTED, State.RUNNING)


@pytest.mark.parametrize(
    ("current", "event", "target"),
    [
        (State.CREATED, Event.EXECUTION_CREATED, State.VALIDATING),
        (State.VALIDATING, Event.VALIDATION_PASSED, State.PLANNING),
        (State.PLANNING, Event.PLAN_VALIDATED, State.RUNNING),
        (State.RUNNING, Event.OPERATION_COMPLETED, State.RUNNING),
        (State.RUNNING, Event.INVESTIGATION_REQUIRED, State.INVESTIGATING),
        (State.RUNNING, Event.REPLAN_REQUIRED, State.PLANNING),
        (State.RUNNING, Event.OPERATION_COMPLETED, State.VERIFYING),
        (State.VERIFYING, Event.VERIFICATION_PASSED, State.REPORTING),
        (State.REPORTING, Event.EXECUTION_FINALIZED, State.COMPLETED),
        (State.REPORTING, Event.EXECUTION_FINALIZED, State.PARTIALLY_COMPLETED),
        (
            State.AWAITING_USER_INPUT,
            Event.USER_INPUT_RECEIVED,
            State.VALIDATING,
        ),
    ],
)
def test_permitted_transition(
    current: State,
    event: Event,
    target: State,
) -> None:
    validate_read_only_transition(current, event, target)


@pytest.mark.parametrize(
    ("current", "event", "target"),
    [
        (State.CREATED, Event.MODIFICATION_STARTED, State.MODIFYING),
        (State.PLANNING, Event.MODIFICATION_STARTED, State.MODIFYING),
        (State.AWAITING_APPROVAL, Event.APPROVAL_GRANTED, State.MODIFYING),
        (State.RECOVERING, Event.MODIFICATION_STARTED, State.MODIFYING),
        (State.CREATED, Event.PLAN_VALIDATED, State.RUNNING),
        (State.VALIDATING, Event.VALIDATION_PASSED, State.COMPLETED),
        (State.RUNNING, Event.EXECUTION_FINALIZED, State.COMPLETED),
        (State.RUNNING, Event.APPROVAL_REQUIRED, State.AWAITING_APPROVAL),
        (State.PLANNING, Event.PLAN_CREATED, State.RUNNING),
        (State.VERIFYING, Event.RECOVERY_REQUIRED, State.RECOVERING),
    ],
)
def test_invalid_transition(
    current: State,
    event: Event,
    target: State,
) -> None:
    with pytest.raises(InvalidWorkflowTransitionError):
        validate_read_only_transition(current, event, target)
