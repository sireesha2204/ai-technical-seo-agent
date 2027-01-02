"""Verify integrated read-only workflow controls."""

from dataclasses import replace
from uuid import uuid4

import pytest

from app.domain.execution_state import ExecutionState as State
from app.domain.scope import ExecutionScope
from app.domain.workflow_coordinator import (
    WorkflowControlContext,
    prepare_read_only_transition,
)
from app.domain.workflow_event import WorkflowEvent as Event
from app.domain.workflow_guards import (
    CompletionAssessment,
    ExecutionSnapshot,
    StaleExecutionVersionError,
    TransitionRequest,
    WorkflowGuardError,
)

pytestmark = pytest.mark.unit


@pytest.fixture
def snapshot() -> ExecutionSnapshot:
    return ExecutionSnapshot(
        scope=ExecutionScope(uuid4(), uuid4(), uuid4()),
        state=State.RUNNING,
        state_version=5,
    )


@pytest.fixture
def context(snapshot: ExecutionSnapshot) -> WorkflowControlContext:
    return WorkflowControlContext(
        scope=snapshot.scope,
        state_version=5,
        authorization_current=True,
        policy_allows_progress=True,
        resources_available=True,
        has_in_flight_operations=False,
        has_useful_results=True,
        evidence_preserved=True,
        report_generated=True,
    )


def make_request(
    snapshot: ExecutionSnapshot,
    event: Event = Event.OPERATION_COMPLETED,
    target: State = State.VERIFYING,
) -> TransitionRequest:
    return TransitionRequest(
        scope=snapshot.scope,
        expected_state=snapshot.state,
        expected_version=snapshot.state_version,
        event=event,
        target_state=target,
    )


def test_normal_progress(snapshot, context) -> None:
    result = prepare_read_only_transition(snapshot, make_request(snapshot), context)

    assert result.next_state is State.VERIFYING
    assert result.state_version == 6


@pytest.mark.parametrize(
    "field",
    [
        "authorization_current",
        "policy_allows_progress",
        "resources_available",
    ],
)
def test_safety_conditions_required(snapshot, context, field) -> None:
    invalid = replace(context, **{field: False})

    with pytest.raises(WorkflowGuardError):
        prepare_read_only_transition(snapshot, make_request(snapshot), invalid)


@pytest.mark.parametrize(
    ("state", "event"),
    [
        (State.CREATED, Event.EXECUTION_CREATED),
        (State.AWAITING_USER_INPUT, Event.USER_INPUT_RECEIVED),
    ],
)
def test_entering_validation(snapshot, context, state, event) -> None:
    current = replace(snapshot, state=state)
    unvalidated = replace(context, authorization_current=False)

    result = prepare_read_only_transition(
        current,
        make_request(current, event, State.VALIDATING),
        unvalidated,
    )

    assert result.next_state is State.VALIDATING


def test_untrusted_interruption_rejected(snapshot, context) -> None:
    request = make_request(snapshot, Event.CANCELLATION_REQUESTED, State.REPORTING)

    with pytest.raises(WorkflowGuardError):
        prepare_read_only_transition(snapshot, request, context)


def test_stale_context(snapshot, context) -> None:
    with pytest.raises(StaleExecutionVersionError):
        prepare_read_only_transition(
            snapshot,
            make_request(snapshot),
            replace(context, state_version=4),
        )


def test_context_scope_mismatch(snapshot, context) -> None:
    invalid = replace(
        context,
        scope=ExecutionScope(uuid4(), uuid4(), uuid4()),
    )

    with pytest.raises(WorkflowGuardError):
        prepare_read_only_transition(snapshot, make_request(snapshot), invalid)


@pytest.mark.parametrize(
    "event",
    [
        Event.CANCELLATION_REQUESTED,
        Event.AUTHORIZATION_REVOKED,
        Event.BUDGET_EXHAUSTED,
    ],
)
def test_interruption_reporting(snapshot, context, event) -> None:
    interrupted = replace(
        context,
        interruption_event=event,
        authorization_current=False,
        resources_available=False,
    )

    result = prepare_read_only_transition(
        snapshot,
        make_request(snapshot, event, State.REPORTING),
        interrupted,
    )

    assert result.next_state is State.REPORTING


def test_in_flight_operations_block_reporting(snapshot, context) -> None:
    interrupted = replace(
        context,
        interruption_event=Event.CANCELLATION_REQUESTED,
        has_in_flight_operations=True,
    )

    with pytest.raises(WorkflowGuardError, match="must settle"):
        prepare_read_only_transition(
            snapshot,
            make_request(snapshot, Event.CANCELLATION_REQUESTED, State.REPORTING),
            interrupted,
        )


def test_evidence_must_be_preserved(snapshot, context) -> None:
    interrupted = replace(
        context,
        interruption_event=Event.BUDGET_EXHAUSTED,
        evidence_preserved=False,
    )

    with pytest.raises(WorkflowGuardError, match="evidence"):
        prepare_read_only_transition(
            snapshot,
            make_request(snapshot, Event.BUDGET_EXHAUSTED, State.REPORTING),
            interrupted,
        )


def test_interruption_prevents_normal_progress(snapshot, context) -> None:
    interrupted = replace(
        context,
        interruption_event=Event.AUTHORIZATION_REVOKED,
    )

    with pytest.raises(WorkflowGuardError):
        prepare_read_only_transition(snapshot, make_request(snapshot), interrupted)


@pytest.mark.parametrize(
    ("event", "useful", "target"),
    [
        (Event.CANCELLATION_REQUESTED, True, State.CANCELLED),
        (Event.AUTHORIZATION_REVOKED, True, State.BLOCKED),
        (Event.BUDGET_EXHAUSTED, True, State.PARTIALLY_COMPLETED),
        (Event.BUDGET_EXHAUSTED, False, State.FAILED),
    ],
)
def test_interruption_finalization(snapshot, context, event, useful, target) -> None:
    reporting = replace(snapshot, state=State.REPORTING)

    interrupted = replace(
        context,
        interruption_event=event,
        has_useful_results=useful,
    )

    result = prepare_read_only_transition(
        reporting,
        make_request(reporting, Event.EXECUTION_FINALIZED, target),
        interrupted,
    )

    assert result.next_state is target


def test_interrupted_execution_cannot_complete(snapshot, context) -> None:
    reporting = replace(snapshot, state=State.REPORTING)

    interrupted = replace(
        context,
        interruption_event=Event.BUDGET_EXHAUSTED,
    )

    with pytest.raises(WorkflowGuardError, match="Invalid interruption"):
        prepare_read_only_transition(
            reporting,
            make_request(reporting, Event.EXECUTION_FINALIZED, State.COMPLETED),
            interrupted,
        )


def test_report_required_for_finalization(snapshot, context) -> None:
    reporting = replace(snapshot, state=State.REPORTING)

    with pytest.raises(WorkflowGuardError, match="report is required"):
        prepare_read_only_transition(
            reporting,
            make_request(reporting, Event.EXECUTION_FINALIZED, State.FAILED),
            replace(context, report_generated=False),
        )


def test_normal_completion(snapshot, context) -> None:
    reporting = replace(snapshot, state=State.REPORTING)

    assessment = CompletionAssessment(
        scope=reporting.scope,
        state_version=reporting.state_version,
        acceptance_criteria_passed=True,
        required_evidence_collected=True,
        verification_completed=True,
        report_generated=True,
        mandatory_safety_conditions_resolved=True,
    )

    result = prepare_read_only_transition(
        reporting,
        make_request(reporting, Event.EXECUTION_FINALIZED, State.COMPLETED),
        context,
        assessment,
    )

    assert result.next_state is State.COMPLETED


def test_denied_validation_can_block_execution(snapshot, context) -> None:
    current = replace(snapshot, state=State.VALIDATING)

    denied = replace(
        context,
        authorization_current=False,
        policy_allows_progress=False,
    )

    result = prepare_read_only_transition(
        current,
        make_request(current, Event.VALIDATION_FAILED, State.BLOCKED),
        denied,
    )

    assert result.next_state is State.BLOCKED
