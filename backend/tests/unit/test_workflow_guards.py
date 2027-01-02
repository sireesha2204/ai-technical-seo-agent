"""Verify execution version and completion guards."""

from dataclasses import replace
from uuid import uuid4

import pytest

from app.domain.execution_state import ExecutionState as State
from app.domain.scope import ExecutionScope
from app.domain.workflow_event import WorkflowEvent as Event
from app.domain.workflow_guards import (
    MAX_STATE_VERSION,
    CompletionAssessment,
    ExecutionSnapshot,
    StaleExecutionVersionError,
    TransitionRequest,
    WorkflowGuardError,
    propose_read_only_transition,
)
from app.domain.workflow_transition import InvalidWorkflowTransitionError

pytestmark = pytest.mark.unit


@pytest.fixture
def snapshot() -> ExecutionSnapshot:
    return ExecutionSnapshot(
        scope=ExecutionScope(uuid4(), uuid4(), uuid4()),
        state=State.RUNNING,
        state_version=5,
    )


def request_for(snapshot: ExecutionSnapshot) -> TransitionRequest:
    return TransitionRequest(
        scope=snapshot.scope,
        expected_state=snapshot.state,
        expected_version=snapshot.state_version,
        event=Event.OPERATION_COMPLETED,
        target_state=State.VERIFYING,
    )


@pytest.fixture
def reporting_snapshot(snapshot: ExecutionSnapshot) -> ExecutionSnapshot:
    return replace(snapshot, state=State.REPORTING)


@pytest.fixture
def completion_request(
    reporting_snapshot: ExecutionSnapshot,
) -> TransitionRequest:
    return replace(
        request_for(reporting_snapshot),
        event=Event.EXECUTION_FINALIZED,
        target_state=State.COMPLETED,
    )


@pytest.fixture
def assessment(
    reporting_snapshot: ExecutionSnapshot,
) -> CompletionAssessment:
    return CompletionAssessment(
        scope=reporting_snapshot.scope,
        state_version=reporting_snapshot.state_version,
        acceptance_criteria_passed=True,
        required_evidence_collected=True,
        verification_completed=True,
        report_generated=True,
        mandatory_safety_conditions_resolved=True,
    )


def test_valid_transition(snapshot: ExecutionSnapshot) -> None:
    result = propose_read_only_transition(snapshot, request_for(snapshot))

    assert result.previous_state is State.RUNNING
    assert result.next_state is State.VERIFYING
    assert result.previous_version == 5
    assert result.state_version == 6
    assert result.scope == snapshot.scope
    assert snapshot.state_version == 5


def test_stale_version_rejected(snapshot: ExecutionSnapshot) -> None:
    request = replace(request_for(snapshot), expected_version=4)

    with pytest.raises(StaleExecutionVersionError):
        propose_read_only_transition(snapshot, request)


def test_scope_mismatch_rejected(snapshot: ExecutionSnapshot) -> None:
    request = replace(
        request_for(snapshot),
        scope=ExecutionScope(uuid4(), uuid4(), uuid4()),
    )

    with pytest.raises(WorkflowGuardError, match="scope mismatch"):
        propose_read_only_transition(snapshot, request)


def test_expected_state_mismatch(snapshot: ExecutionSnapshot) -> None:
    request = replace(
        request_for(snapshot),
        expected_state=State.PLANNING,
    )

    with pytest.raises(WorkflowGuardError, match="state mismatch"):
        propose_read_only_transition(snapshot, request)


@pytest.mark.parametrize(
    ("current_version", "expected_version"),
    [
        (0, 1),
        (1, 0),
        (-1, 1),
        (1, True),
        (True, 1),
        (MAX_STATE_VERSION + 1, MAX_STATE_VERSION + 1),
    ],
)
def test_invalid_versions(
    snapshot: ExecutionSnapshot,
    current_version: int,
    expected_version: int,
) -> None:
    current = replace(snapshot, state_version=current_version)

    request = replace(
        request_for(current),
        expected_version=expected_version,
    )

    with pytest.raises(WorkflowGuardError, match="Invalid execution"):
        propose_read_only_transition(current, request)


def test_version_limit(snapshot: ExecutionSnapshot) -> None:
    current = replace(snapshot, state_version=MAX_STATE_VERSION)

    with pytest.raises(WorkflowGuardError, match="version limit"):
        propose_read_only_transition(current, request_for(current))


def test_completion_requires_assessment(
    reporting_snapshot: ExecutionSnapshot,
    completion_request: TransitionRequest,
) -> None:
    with pytest.raises(WorkflowGuardError, match="assessment is required"):
        propose_read_only_transition(reporting_snapshot, completion_request)


def test_valid_completion(
    reporting_snapshot: ExecutionSnapshot,
    completion_request: TransitionRequest,
    assessment: CompletionAssessment,
) -> None:
    result = propose_read_only_transition(
        reporting_snapshot,
        completion_request,
        assessment,
    )

    assert result.next_state is State.COMPLETED
    assert result.state_version == 6


@pytest.mark.parametrize(
    "field",
    [
        "acceptance_criteria_passed",
        "required_evidence_collected",
        "verification_completed",
        "report_generated",
        "mandatory_safety_conditions_resolved",
    ],
)
def test_incomplete_assessment(
    reporting_snapshot: ExecutionSnapshot,
    completion_request: TransitionRequest,
    assessment: CompletionAssessment,
    field: str,
) -> None:
    incomplete = replace(assessment, **{field: False})

    with pytest.raises(WorkflowGuardError, match="conditions failed"):
        propose_read_only_transition(
            reporting_snapshot,
            completion_request,
            incomplete,
        )


def test_assessment_scope_mismatch(
    reporting_snapshot: ExecutionSnapshot,
    completion_request: TransitionRequest,
    assessment: CompletionAssessment,
) -> None:
    invalid = replace(
        assessment,
        scope=ExecutionScope(uuid4(), uuid4(), uuid4()),
    )

    with pytest.raises(WorkflowGuardError, match="assessment mismatch"):
        propose_read_only_transition(reporting_snapshot, completion_request, invalid)


def test_stale_assessment(
    reporting_snapshot: ExecutionSnapshot,
    completion_request: TransitionRequest,
    assessment: CompletionAssessment,
) -> None:
    invalid = replace(assessment, state_version=4)

    with pytest.raises(WorkflowGuardError, match="assessment mismatch"):
        propose_read_only_transition(reporting_snapshot, completion_request, invalid)


def test_illegal_transition(snapshot: ExecutionSnapshot) -> None:
    request = replace(
        request_for(snapshot),
        target_state=State.MODIFYING,
        event=Event.MODIFICATION_STARTED,
    )

    with pytest.raises(InvalidWorkflowTransitionError):
        propose_read_only_transition(snapshot, request)


def test_self_transition_increments_version(
    snapshot: ExecutionSnapshot,
) -> None:
    request = replace(request_for(snapshot), target_state=State.RUNNING)

    result = propose_read_only_transition(snapshot, request)

    assert result.previous_state is result.next_state
    assert result.state_version == 6
