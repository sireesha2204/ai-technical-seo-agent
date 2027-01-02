"""Application-level execution workflow proposal service."""

from collections.abc import Callable
from dataclasses import dataclass

from app.domain.exceptions import ScopeMismatchError
from app.domain.scope import ExecutionScope
from app.domain.unit_of_work import (
    UnitOfWork,
    UnitOfWorkFactory,
)
from app.domain.workflow_coordinator import (
    WorkflowControlContext,
    prepare_read_only_transition,
)
from app.domain.workflow_guards import (
    CompletionAssessment,
    ExecutionSnapshot,
    StaleExecutionVersionError,
    TransitionProposal,
    TransitionRequest,
    WorkflowGuardError,
    validate_state_version,
)
from app.services.commands import InvalidServiceRequestError


@dataclass(frozen=True, slots=True)
class WorkflowControlEvidence:
    """Trusted safety context and optional completion assessment."""

    context: WorkflowControlContext
    completion: CompletionAssessment | None = None


WorkflowControlProvider = Callable[
    [UnitOfWork, ExecutionSnapshot],
    WorkflowControlEvidence,
]


class ExecutionWorkflowService:
    """Prepare guarded transitions for internal execution workers."""

    def __init__(
        self,
        unit_of_work_factory: UnitOfWorkFactory,
        control_provider: WorkflowControlProvider,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._control_provider = control_provider

    def prepare_transition(
        self,
        request: TransitionRequest,
    ) -> TransitionProposal:
        if not isinstance(request, TransitionRequest):
            raise InvalidServiceRequestError("Workflow transition request is required.")

        if not isinstance(request.scope, ExecutionScope):
            raise InvalidServiceRequestError("Execution scope is required.")

        validate_state_version(request.expected_version)

        with self._unit_of_work_factory() as uow:
            snapshot = uow.executions.get_read_only_snapshot(request.scope)

            if not isinstance(snapshot, ExecutionSnapshot):
                raise WorkflowGuardError("Execution snapshot is unavailable.")

            if snapshot.scope != request.scope:
                raise ScopeMismatchError()

            validate_state_version(snapshot.state_version)

            if snapshot.state_version != request.expected_version:
                raise StaleExecutionVersionError("Execution version has changed.")

            if snapshot.state is not request.expected_state:
                raise WorkflowGuardError("Expected execution state mismatch.")

            evidence = self._control_provider(
                uow,
                snapshot,
            )

            if not isinstance(
                evidence,
                WorkflowControlEvidence,
            ) or not isinstance(
                evidence.context,
                WorkflowControlContext,
            ):
                raise WorkflowGuardError("Trusted workflow evidence is required.")

            if evidence.completion is not None:
                if not isinstance(
                    evidence.completion,
                    CompletionAssessment,
                ):
                    raise WorkflowGuardError("Invalid completion evidence.")

                validate_state_version(evidence.completion.state_version)

                if (
                    evidence.completion.scope != snapshot.scope
                    or evidence.completion.state_version != snapshot.state_version
                ):
                    raise WorkflowGuardError("Completion evidence scope or version mismatch.")

            return prepare_read_only_transition(
                snapshot=snapshot,
                request=request,
                context=evidence.context,
                completion=evidence.completion,
            )
