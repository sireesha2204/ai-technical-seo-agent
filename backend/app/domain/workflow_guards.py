"""Domain-level workflow version and completion guards."""

from dataclasses import dataclass

from app.domain.exceptions import DomainError
from app.domain.execution_state import ExecutionState
from app.domain.scope import ExecutionScope
from app.domain.workflow_event import WorkflowEvent
from app.domain.workflow_transition import validate_read_only_transition

MAX_STATE_VERSION = 2_147_483_647


class WorkflowGuardError(DomainError):
    """Workflow guard rejected the requested transition."""

    code = "WORKFLOW_GUARD_REJECTED"


class StaleExecutionVersionError(WorkflowGuardError):
    """Execution version has changed."""

    code = "STALE_EXECUTION_VERSION"


@dataclass(frozen=True, slots=True)
class ExecutionSnapshot:
    """Current execution state loaded from trusted persistence."""

    scope: ExecutionScope
    state: ExecutionState
    state_version: int


@dataclass(frozen=True, slots=True)
class TransitionRequest:
    """Structured request for a workflow transition."""

    scope: ExecutionScope
    expected_state: ExecutionState
    expected_version: int
    event: WorkflowEvent
    target_state: ExecutionState


@dataclass(frozen=True, slots=True)
class CompletionAssessment:
    """Completion conditions evaluated by trusted application logic."""

    scope: ExecutionScope
    state_version: int
    acceptance_criteria_passed: bool
    required_evidence_collected: bool
    verification_completed: bool
    report_generated: bool
    mandatory_safety_conditions_resolved: bool

    def is_complete(self) -> bool:
        return all(
            value is True
            for value in (
                self.acceptance_criteria_passed,
                self.required_evidence_collected,
                self.verification_completed,
                self.report_generated,
                self.mandatory_safety_conditions_resolved,
            )
        )


@dataclass(frozen=True, slots=True)
class TransitionProposal:
    """Validated transition proposal awaiting authorized persistence."""

    scope: ExecutionScope
    previous_state: ExecutionState
    next_state: ExecutionState
    event: WorkflowEvent
    previous_version: int
    state_version: int


def validate_state_version(version: int) -> None:
    """Reject invalid PostgreSQL integer state versions."""

    if (
        not isinstance(version, int)
        or isinstance(version, bool)
        or not 1 <= version <= MAX_STATE_VERSION
    ):
        raise WorkflowGuardError("Invalid execution state version.")


def propose_read_only_transition(
    snapshot: ExecutionSnapshot,
    request: TransitionRequest,
    completion: CompletionAssessment | None = None,
) -> TransitionProposal:
    """Evaluate structural and version guards without committing changes."""

    if (
        not isinstance(snapshot.scope, ExecutionScope)
        or not isinstance(request.scope, ExecutionScope)
        or snapshot.scope != request.scope
    ):
        raise WorkflowGuardError("Execution scope mismatch.")

    validate_state_version(snapshot.state_version)
    validate_state_version(request.expected_version)

    if snapshot.state_version != request.expected_version:
        raise StaleExecutionVersionError("Execution version has changed.")

    if request.expected_state is not snapshot.state:
        raise WorkflowGuardError("Expected execution state mismatch.")

    validate_read_only_transition(
        snapshot.state,
        request.event,
        request.target_state,
    )

    if snapshot.state_version == MAX_STATE_VERSION:
        raise WorkflowGuardError("Execution version limit reached.")

    if request.target_state is ExecutionState.COMPLETED:
        if not isinstance(completion, CompletionAssessment):
            raise WorkflowGuardError("Completion assessment is required.")

        validate_state_version(completion.state_version)

        if completion.scope != snapshot.scope or completion.state_version != snapshot.state_version:
            raise WorkflowGuardError("Completion assessment mismatch.")

        if not completion.is_complete():
            raise WorkflowGuardError("Mandatory completion conditions failed.")

    return TransitionProposal(
        scope=snapshot.scope,
        previous_state=snapshot.state,
        next_state=request.target_state,
        event=request.event,
        previous_version=snapshot.state_version,
        state_version=snapshot.state_version + 1,
    )
