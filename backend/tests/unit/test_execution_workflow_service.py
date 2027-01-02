"""Execution workflow application service tests."""

from dataclasses import replace
from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from app.domain.exceptions import ScopeMismatchError
from app.domain.execution_state import ExecutionState as State
from app.domain.scope import ExecutionScope
from app.domain.workflow_coordinator import WorkflowControlContext
from app.domain.workflow_event import WorkflowEvent as Event
from app.domain.workflow_guards import (
    CompletionAssessment,
    ExecutionSnapshot,
    StaleExecutionVersionError,
    TransitionRequest,
    WorkflowGuardError,
)
from app.services.commands import InvalidServiceRequestError
from app.services.execution_workflow_service import (
    ExecutionWorkflowService,
    WorkflowControlEvidence,
)

pytestmark = pytest.mark.unit


@pytest.fixture
def scope() -> ExecutionScope:
    return ExecutionScope(
        uuid4(),
        uuid4(),
        uuid4(),
    )


@pytest.fixture
def snapshot(scope: ExecutionScope) -> ExecutionSnapshot:
    return ExecutionSnapshot(
        scope=scope,
        state=State.RUNNING,
        state_version=3,
    )


@pytest.fixture
def request_data(
    scope: ExecutionScope,
) -> TransitionRequest:
    return TransitionRequest(
        scope=scope,
        expected_state=State.RUNNING,
        expected_version=3,
        event=Event.OPERATION_COMPLETED,
        target_state=State.RUNNING,
    )


@pytest.fixture
def context(
    scope: ExecutionScope,
) -> WorkflowControlContext:
    return WorkflowControlContext(
        scope=scope,
        state_version=3,
        authorization_current=True,
        policy_allows_progress=True,
        resources_available=True,
        has_in_flight_operations=False,
        has_useful_results=True,
        evidence_preserved=True,
        report_generated=False,
    )


@pytest.fixture
def uow(
    snapshot: ExecutionSnapshot,
) -> MagicMock:
    mock = MagicMock()
    mock.__enter__.return_value = mock
    mock.__exit__.return_value = False

    mock.executions.get_read_only_snapshot.return_value = snapshot

    return mock


@pytest.fixture
def factory(uow: MagicMock) -> MagicMock:
    return MagicMock(return_value=uow)


@pytest.fixture
def provider(
    context: WorkflowControlContext,
) -> MagicMock:
    return MagicMock(return_value=WorkflowControlEvidence(context=context))


def test_valid_transition_proposal(
    request_data: TransitionRequest,
    snapshot: ExecutionSnapshot,
    uow: MagicMock,
    factory: MagicMock,
    provider: MagicMock,
) -> None:
    service = ExecutionWorkflowService(
        factory,
        provider,
    )

    proposal = service.prepare_transition(request_data)

    assert proposal.scope == request_data.scope
    assert proposal.previous_state is State.RUNNING
    assert proposal.next_state is State.RUNNING
    assert proposal.previous_version == 3
    assert proposal.state_version == 4

    provider.assert_called_once_with(
        uow,
        snapshot,
    )

    uow.commit.assert_not_called()
    uow.__exit__.assert_called_once()


def test_missing_execution_rejected(
    request_data: TransitionRequest,
    uow: MagicMock,
    factory: MagicMock,
    provider: MagicMock,
) -> None:
    uow.executions.get_read_only_snapshot.return_value = None

    service = ExecutionWorkflowService(
        factory,
        provider,
    )

    with pytest.raises(WorkflowGuardError):
        service.prepare_transition(request_data)

    provider.assert_not_called()


def test_snapshot_scope_mismatch(
    request_data: TransitionRequest,
    snapshot: ExecutionSnapshot,
    uow: MagicMock,
    factory: MagicMock,
    provider: MagicMock,
) -> None:
    uow.executions.get_read_only_snapshot.return_value = replace(
        snapshot,
        scope=ExecutionScope(uuid4(), uuid4(), uuid4()),
    )

    service = ExecutionWorkflowService(
        factory,
        provider,
    )

    with pytest.raises(ScopeMismatchError):
        service.prepare_transition(request_data)

    provider.assert_not_called()


def test_stale_execution_version_rejected(
    request_data: TransitionRequest,
    factory: MagicMock,
    provider: MagicMock,
) -> None:
    request = replace(
        request_data,
        expected_version=2,
    )

    service = ExecutionWorkflowService(
        factory,
        provider,
    )

    with pytest.raises(StaleExecutionVersionError):
        service.prepare_transition(request)

    provider.assert_not_called()


def test_expected_state_mismatch_rejected(
    request_data: TransitionRequest,
    factory: MagicMock,
    provider: MagicMock,
) -> None:
    request = replace(
        request_data,
        expected_state=State.PLANNING,
    )

    service = ExecutionWorkflowService(
        factory,
        provider,
    )

    with pytest.raises(WorkflowGuardError):
        service.prepare_transition(request)

    provider.assert_not_called()


def test_missing_trusted_evidence_rejected(
    request_data: TransitionRequest,
    factory: MagicMock,
    provider: MagicMock,
) -> None:
    provider.return_value = None

    service = ExecutionWorkflowService(
        factory,
        provider,
    )

    with pytest.raises(WorkflowGuardError):
        service.prepare_transition(request_data)


def test_stale_control_context_rejected(
    request_data: TransitionRequest,
    context: WorkflowControlContext,
    factory: MagicMock,
    provider: MagicMock,
) -> None:
    provider.return_value = WorkflowControlEvidence(
        context=replace(
            context,
            state_version=2,
        )
    )

    service = ExecutionWorkflowService(
        factory,
        provider,
    )

    with pytest.raises(StaleExecutionVersionError):
        service.prepare_transition(request_data)


@pytest.mark.parametrize(
    "condition",
    [
        "authorization_current",
        "policy_allows_progress",
        "resources_available",
    ],
)
def test_mandatory_safety_condition_rejected(
    condition: str,
    request_data: TransitionRequest,
    context: WorkflowControlContext,
    factory: MagicMock,
    provider: MagicMock,
) -> None:
    provider.return_value = WorkflowControlEvidence(
        context=replace(
            context,
            **{condition: False},
        )
    )

    service = ExecutionWorkflowService(
        factory,
        provider,
    )

    with pytest.raises(WorkflowGuardError):
        service.prepare_transition(request_data)


def test_untrusted_interruption_rejected(
    request_data: TransitionRequest,
    factory: MagicMock,
    provider: MagicMock,
) -> None:
    request = replace(
        request_data,
        event=Event.CANCELLATION_REQUESTED,
        target_state=State.REPORTING,
    )

    service = ExecutionWorkflowService(
        factory,
        provider,
    )

    with pytest.raises(WorkflowGuardError):
        service.prepare_transition(request)


@pytest.mark.parametrize(
    "include_completion",
    [False, True],
)
def test_completion_evidence_required(
    include_completion: bool,
    request_data: TransitionRequest,
    snapshot: ExecutionSnapshot,
    context: WorkflowControlContext,
    uow: MagicMock,
    factory: MagicMock,
    provider: MagicMock,
) -> None:
    uow.executions.get_read_only_snapshot.return_value = replace(
        snapshot,
        state=State.REPORTING,
    )

    request = replace(
        request_data,
        expected_state=State.REPORTING,
        event=Event.EXECUTION_FINALIZED,
        target_state=State.COMPLETED,
    )

    completion = (
        CompletionAssessment(
            scope=snapshot.scope,
            state_version=3,
            acceptance_criteria_passed=True,
            required_evidence_collected=True,
            verification_completed=True,
            report_generated=True,
            mandatory_safety_conditions_resolved=True,
        )
        if include_completion
        else None
    )

    provider.return_value = WorkflowControlEvidence(
        context=replace(
            context,
            report_generated=True,
        ),
        completion=completion,
    )

    service = ExecutionWorkflowService(
        factory,
        provider,
    )

    if include_completion:
        proposal = service.prepare_transition(request)

        assert proposal.next_state is State.COMPLETED
        assert proposal.state_version == 4
    else:
        with pytest.raises(WorkflowGuardError):
            service.prepare_transition(request)

    uow.commit.assert_not_called()


def test_invalid_request_rejected(
    factory: MagicMock,
    provider: MagicMock,
) -> None:
    service = ExecutionWorkflowService(
        factory,
        provider,
    )

    with pytest.raises(InvalidServiceRequestError):
        service.prepare_transition(None)

    factory.assert_not_called()
    provider.assert_not_called()
