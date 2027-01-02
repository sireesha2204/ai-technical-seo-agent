"""Integrated read-only workflow domain coordinator."""

from dataclasses import dataclass

from app.domain.execution_state import ExecutionState as State
from app.domain.scope import ExecutionScope
from app.domain.workflow_categories import TERMINAL_STATES
from app.domain.workflow_event import WorkflowEvent as Event
from app.domain.workflow_guards import (
    CompletionAssessment,
    ExecutionSnapshot,
    StaleExecutionVersionError,
    TransitionProposal,
    TransitionRequest,
    WorkflowGuardError,
    propose_read_only_transition,
    validate_state_version,
)
from app.domain.workflow_safety import (
    INTERRUPTION_EVENTS,
    evaluate_read_only_interruption,
)


@dataclass(frozen=True, slots=True)
class WorkflowControlContext:
    """Trusted application context for an execution version."""

    scope: ExecutionScope
    state_version: int
    authorization_current: bool
    policy_allows_progress: bool
    resources_available: bool
    has_in_flight_operations: bool
    has_useful_results: bool
    evidence_preserved: bool
    report_generated: bool
    interruption_event: Event | None = None


def prepare_read_only_transition(
    snapshot: ExecutionSnapshot,
    request: TransitionRequest,
    context: WorkflowControlContext,
    completion: CompletionAssessment | None = None,
) -> TransitionProposal:
    """Prepare a guarded transition without committing state changes."""

    if context.scope != snapshot.scope:
        raise WorkflowGuardError("Workflow context scope mismatch.")

    validate_state_version(context.state_version)

    if context.state_version != snapshot.state_version:
        raise StaleExecutionVersionError("Workflow context is stale.")

    if not all(
        isinstance(value, bool)
        for value in (
            context.authorization_current,
            context.policy_allows_progress,
            context.resources_available,
            context.has_in_flight_operations,
            context.has_useful_results,
            context.evidence_preserved,
            context.report_generated,
        )
    ):
        raise WorkflowGuardError("Invalid workflow control context.")

    if context.interruption_event is not None:
        _validate_interruption(snapshot, request, context)

    elif request.event in INTERRUPTION_EVENTS:
        raise WorkflowGuardError("Trusted interruption context required.")

    else:
        _validate_normal_progress(snapshot, request, context)

    return propose_read_only_transition(
        snapshot,
        request,
        completion,
    )


def _validate_interruption(
    snapshot: ExecutionSnapshot,
    request: TransitionRequest,
    context: WorkflowControlContext,
) -> None:
    """Validate safe interruption reporting or finalization."""

    event = context.interruption_event

    if event is None:
        raise WorkflowGuardError("Interruption context required.")

    plan = evaluate_read_only_interruption(
        snapshot.state,
        event,
        has_in_flight_operations=context.has_in_flight_operations,
        has_useful_results=context.has_useful_results,
    )

    if plan.wait_for_operations:
        raise WorkflowGuardError("In-flight operations must settle.")

    if not context.evidence_preserved:
        raise WorkflowGuardError("Available evidence must be preserved.")

    if snapshot.state is State.REPORTING:
        if (
            request.event is not Event.EXECUTION_FINALIZED
            or request.target_state is not plan.recommended_outcome
        ):
            raise WorkflowGuardError("Invalid interruption outcome.")

        if not context.report_generated:
            raise WorkflowGuardError("Execution report is required.")

    elif request.event is not event or request.target_state is not State.REPORTING:
        raise WorkflowGuardError("Interrupted execution must report.")


def _validate_normal_progress(
    snapshot: ExecutionSnapshot,
    request: TransitionRequest,
    context: WorkflowControlContext,
) -> None:
    """Require trusted safety conditions for normal progress."""

    entering_validation = request.target_state is State.VALIDATING and snapshot.state in {
        State.CREATED,
        State.AWAITING_USER_INPUT,
    }

    validation_rejected = (
        snapshot.state in {State.VALIDATING, State.PLANNING}
        and request.event is Event.VALIDATION_FAILED
        and request.target_state in {State.BLOCKED, State.FAILED}
    )

    if not entering_validation and not validation_rejected:
        if not context.authorization_current:
            raise WorkflowGuardError("Current authorization required.")

        if not context.policy_allows_progress:
            raise WorkflowGuardError("Execution policy denied progress.")

        if not context.resources_available:
            raise WorkflowGuardError("Execution resources unavailable.")

    if request.target_state is State.REPORTING or request.target_state in TERMINAL_STATES:
        if context.has_in_flight_operations:
            raise WorkflowGuardError("In-flight operations must settle.")

        if not context.evidence_preserved:
            raise WorkflowGuardError("Available evidence must be preserved.")

    if (
        snapshot.state is State.REPORTING
        and request.target_state in TERMINAL_STATES
        and not context.report_generated
    ):
        raise WorkflowGuardError("Execution report is required.")
