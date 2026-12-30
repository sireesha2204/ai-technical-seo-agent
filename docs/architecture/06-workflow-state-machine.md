# Workflow State Machine Architecture

## 1. Document Information

Project: AI-Powered Autonomous Technical SEO Engineer
Document ID: SEO-ARCH-006
Version: 0.1.0
Status: Draft

Related Documents:

- Software Requirements Specification
- Agent Decision Rules
- Permission Matrix
- Agent Workflows Specification
- Agent Intelligence Architecture
- Skill and Tool Architecture

## 2. Purpose

Define the execution lifecycle, workflow states,
state transitions, execution checkpoints,
approval waiting, cancellation, failure handling,
recovery and completion behavior.

The workflow engine shall coordinate agent
execution without permitting uncontrolled
or unauthorized state transitions.

## 3. Architecture Principles

- Explicit execution states.
- Validated state transitions.
- Durable execution checkpoints.
- Bounded autonomous execution.
- Deterministic policy enforcement.
- Evidence-based completion.
- Safe interruption handling.
- Controlled execution resumption.
- Auditable state changes.
- Concurrency-safe execution.
- Human approval for external modifications.
- Fail-safe behavior.

## 4. Workflow Components

Proposed components:

- WorkflowEngine
- WorkflowState
- WorkflowStateMachine
- TransitionValidator
- ExecutionContext
- ExecutionCheckpoint
- ExecutionRepository
- ApprovalCoordinator
- CancellationController
- RetryController
- RecoveryCoordinator
- CompletionEvaluator
- WorkflowEventPublisher

Proposed location:

backend/app/workflows/

Supporting persistence components shall
reside in the repository and infrastructure
packages.

## 5. Execution State Enumeration

WS-001: CREATED
WS-002: VALIDATING
WS-003: PLANNING
WS-004: RUNNING
WS-005: INVESTIGATING
WS-006: AWAITING_USER_INPUT
WS-007: AWAITING_APPROVAL
WS-008: PREPARING_MODIFICATION
WS-009: MODIFYING
WS-010: VERIFYING
WS-011: RECOVERING
WS-012: REPORTING
WS-013: COMPLETED
WS-014: PARTIALLY_COMPLETED
WS-015: BLOCKED
WS-016: FAILED
WS-017: CANCELLED
WS-018: ESCALATED

These are the proposed canonical execution
states for implementation.

Previous requirements documents shall be
reconciled during architecture review.

## 6. State Definitions

### CREATED

Purpose:

Create an execution record.

Operations:

- Generate execution identifier.
- Associate initiating identity.
- Associate project and website.
- Record requested objective.
- Record creation timestamp.
- Initialize execution budget.

Normal next state:

VALIDATING.

### VALIDATING

Purpose:

Validate execution prerequisites.

Operations:

- Validate request structure.
- Validate authenticated identity.
- Validate project membership.
- Validate website authorization.
- Validate target scope.
- Validate execution mode.
- Validate required configuration.

Possible next states:

- PLANNING
- AWAITING_USER_INPUT
- BLOCKED
- FAILED

### PLANNING

Purpose:

Prepare a validated execution plan.

Operations:

- Interpret structured objective.
- Identify relevant skills.
- Identify required tools.
- Determine dependencies.
- Define completion criteria.
- Estimate execution resources.
- Validate plan structure.
- Record plan version.

Possible next states:

- RUNNING
- AWAITING_USER_INPUT
- BLOCKED
- FAILED

### RUNNING

Purpose:

Execute authorized technical operations.

Operations:

- Retrieve current plan.
- Select eligible operation.
- Validate applicable policies.
- Reserve execution budget.
- Execute registered skill or tool.
- Collect observations.
- Persist evidence.
- Evaluate operation result.

Possible next states:

- RUNNING
- INVESTIGATING
- PLANNING
- AWAITING_USER_INPUT
- AWAITING_APPROVAL
- VERIFYING
- REPORTING

### INVESTIGATING

Purpose:

Evaluate findings and investigate causes.

Operations:

- Retrieve relevant observations.
- Generate diagnostic hypotheses.
- Evaluate supporting evidence.
- Identify contradictory evidence.
- Select additional diagnostic operations.
- Assess confidence.
- Prepare supported recommendations.

Possible next states:

- RUNNING
- PLANNING
- AWAITING_USER_INPUT
- AWAITING_APPROVAL
- VERIFYING
- REPORTING

### AWAITING_USER_INPUT

Purpose:

Wait for essential missing information.

Operations:

- Persist current execution checkpoint.
- Record required information.
- Present clear user request.
- Suspend unnecessary processing.
- Resume after valid user response.

Possible next states:

- VALIDATING
- REPORTING
- CANCELLED

User input shall not automatically expand
authorized website scope.

### AWAITING_APPROVAL

Purpose:

Wait for an authorized modification decision.

Operations:

- Persist exact remediation plan version.
- Record affected resources.
- Record applicable risks.
- Record approval requirements.
- Record expiration policy.
- Suspend modification execution.

Possible next states:

- PREPARING_MODIFICATION
- PLANNING
- REPORTING
- CANCELLED

No external website modification shall
execute while approval is pending.

### PREPARING_MODIFICATION

Purpose:

Validate all modification prerequisites.

Operations:

- Revalidate current authorization.
- Validate exact approved plan version.
- Validate approval expiration.
- Validate target environment.
- Validate expected current resource state.
- Create required backup.
- Validate recovery capability.
- Capture baseline observations.
- Validate staging requirements.

Possible next states:

- MODIFYING
- AWAITING_APPROVAL
- PLANNING
- REPORTING
- ESCALATED

If mandatory prerequisites fail,
modification shall not begin.

### MODIFYING

Purpose:

Execute explicitly approved operations.

Operations:

- Revalidate operation authorization.
- Validate approval scope.
- Validate resource preconditions.
- Execute registered modification adapter.
- Record operation identifier.
- Record actual modification result.
- Persist operation checkpoint.

Possible next states:

- MODIFYING
- VERIFYING
- RECOVERING
- ESCALATED

Uncertain modification outcomes shall
be reconciled before retry.

### VERIFYING

Purpose:

Evaluate actual results against the goal.

Operations:

- Evaluate acceptance criteria.
- Repeat relevant technical checks.
- Compare comparable measurements.
- Validate expected resource state.
- Check visual regressions.
- Check functional regressions.
- Record verification evidence.

Possible next states:

- REPORTING
- INVESTIGATING
- PLANNING
- RECOVERING
- ESCALATED

Successful tool execution alone shall
not establish successful verification.

### RECOVERING

Purpose:

Perform authorized recovery operations.

Operations:

- Stop additional modifications.
- Identify affected resources.
- Retrieve approved recovery procedure.
- Validate current resource state.
- Validate backup integrity.
- Validate recovery authorization.
- Execute supported recovery adapter.
- Verify restored state.
- Record recovery evidence.

Possible next states:

- VERIFYING
- REPORTING
- ESCALATED

Recovery shall not overwrite unrelated
concurrent changes.

### REPORTING

Purpose:

Generate final execution report.

Operations:

- Collect validated findings.
- Collect evidence references.
- Record completed operations.
- Record skipped operations.
- Record failed operations.
- Record unresolved conditions.
- Record modification outcomes.
- Record verification results.
- Record recovery outcomes.
- Determine final execution outcome.

Possible next states:

- COMPLETED
- PARTIALLY_COMPLETED
- BLOCKED
- FAILED
- CANCELLED
- ESCALATED

Report generation shall not fabricate
missing observations.

### COMPLETED

Purpose:

Represent successful goal completion.

Required conditions:

- Mandatory acceptance criteria passed.
- Required evidence collected.
- Required verification completed.
- Final report generated.
- No unresolved mandatory safety condition.

### PARTIALLY_COMPLETED

Purpose:

Represent useful but incomplete execution.

Examples:

- Some authorized pages unavailable.
- Required external data unavailable.
- Execution budget exhausted.
- Some diagnostic conditions unresolved.
- Approved improvement not achieved.
- Modification rolled back successfully.

### BLOCKED

Purpose:

Represent policy or authorization prevention.

Examples:

- Website authorization missing.
- Modification rejected.
- Unsupported execution mode.
- Required operation prohibited.
- Mandatory approval unavailable.

### FAILED

Purpose:

Represent unsuccessful execution.

Examples:

- Unrecoverable application failure.
- Required component unavailable.
- Mandatory operation cannot complete.
- Final report generation cannot complete.

### CANCELLED

Purpose:

Represent safely terminated execution.

Cancellation shall not imply that previous
external modifications were automatically
reversed.

### ESCALATED

Purpose:

Represent required human intervention.

Examples:

- Uncertain external modification state.
- Recovery failure.
- Unsupported recovery procedure.
- Critical unexpected resource change.
- High-risk unresolved condition.

## 7. State Categories

Initial state:

- CREATED

Active states:

- VALIDATING
- PLANNING
- RUNNING
- INVESTIGATING
- PREPARING_MODIFICATION
- MODIFYING
- VERIFYING
- RECOVERING
- REPORTING

Waiting states:

- AWAITING_USER_INPUT
- AWAITING_APPROVAL

Terminal states:

- COMPLETED
- PARTIALLY_COMPLETED
- BLOCKED
- FAILED
- CANCELLED
- ESCALATED

Terminal executions shall not resume directly.

Additional work shall create a new authorized
execution linked to the previous execution.

## 8. Workflow Events

Proposed events:

- EXECUTION_CREATED
- VALIDATION_PASSED
- VALIDATION_FAILED
- PLAN_CREATED
- PLAN_VALIDATED
- OPERATION_STARTED
- OPERATION_COMPLETED
- OPERATION_FAILED
- INVESTIGATION_REQUIRED
- REPLAN_REQUIRED
- USER_INPUT_REQUIRED
- USER_INPUT_RECEIVED
- APPROVAL_REQUIRED
- APPROVAL_GRANTED
- APPROVAL_REJECTED
- APPROVAL_EXPIRED
- APPROVAL_REVOKED
- BACKUP_CREATED
- PRECONDITIONS_VALIDATED
- MODIFICATION_STARTED
- MODIFICATION_COMPLETED
- VERIFICATION_PASSED
- VERIFICATION_FAILED
- REGRESSION_DETECTED
- RECOVERY_REQUIRED
- RECOVERY_COMPLETED
- RECOVERY_FAILED
- CANCELLATION_REQUESTED
- AUTHORIZATION_REVOKED
- BUDGET_EXHAUSTED
- REPORT_GENERATED
- EXECUTION_FINALIZED

Events shall contain validated structured data.

AI-generated event proposals shall not directly
change trusted execution state.

## 9. Transition Validation

Every transition shall validate:

- Current execution state.
- Requested target state.
- Triggering event.
- Allowed transition definition.
- Current execution version.
- Current authorization.
- Applicable policy conditions.
- Required approval conditions.
- Required evidence.
- Resource availability.

Invalid transitions shall be rejected
and recorded.

Example prohibited transitions:

CREATED -> MODIFYING

PLANNING -> MODIFYING

AWAITING_APPROVAL -> MODIFYING

COMPLETED -> RUNNING

RECOVERING -> MODIFYING

A valid approval alone shall not bypass
modification preparation.

## 10. Transition Processing

Conceptual transition algorithm:

1. Load current execution state.
2. Validate execution version.
3. Resolve triggering event.
4. Retrieve permitted transition.
5. Evaluate transition guards.
6. Reject invalid transition.
7. Persist new execution state.
8. Persist transition event.
9. Persist checkpoint.
10. Schedule eligible next operation.

State updates and corresponding durable
events shall be committed consistently.

External operation scheduling shall use
a reliable dispatch mechanism.

## 11. Execution Context

Proposed execution context fields:

- execution_id
- project_id
- website_id
- initiating_user_id
- service_identity_id
- parent_execution_id
- current_state
- state_version
- execution_mode
- goal_reference
- plan_reference
- plan_version
- policy_version
- current_operation_id
- approval_reference
- evidence_references
- remaining_budget
- cancellation_requested
- created_at
- updated_at

Credentials shall not be stored directly
inside execution context records.

## 12. Execution Checkpoints

Checkpoints shall preserve:

- Current execution state.
- Current plan version.
- Completed operation references.
- Pending operation references.
- Evidence references.
- Relevant decision records.
- Remaining execution budget.
- Retry counters.
- Approval references.
- Modification operation references.
- Recovery requirements.

Checkpoints shall be persisted before
entering durable waiting states.

Checkpoint restoration shall revalidate
current authorization and policies.

## 13. Approval Waiting

Approval waiting shall support:

- Durable suspension.
- Approval notification.
- Approval expiration.
- Approval rejection.
- Approval revocation.
- Approval consumption.
- Plan version validation.
- Execution resumption.

The system shall not continuously call
the AI provider while waiting for approval.

Approval shall apply only to the exact
authorized modification plan.

Changed plans shall require renewed
approval where applicable.

## 14. User Input Waiting

The agent shall ask only for information
necessary for meaningful or safe execution.

Examples:

- Missing target website.
- Missing required scope.
- Ambiguous critical constraint.
- Missing integration authorization.

The agent shall persist the reason
for requesting user input.

Waiting executions shall support expiration
and cancellation according to policy.

## 15. Retry Architecture

Retryable conditions may include:

- Temporary network failure.
- Transient service unavailability.
- Supported rate limiting.
- Temporary provider failure.

Proposed default:

Maximum transient retries: 2.

Retry behavior shall support:

- Bounded attempts.
- Controlled backoff.
- Retry-After handling where applicable.
- Timeout enforcement.
- Cancellation checks.
- Budget checks.

Non-retryable conditions include:

- Invalid authorization.
- Unsupported operation.
- Prohibited network destination.
- Invalid modification approval.

Modification operations shall not be
blindly retried after uncertain outcomes.

## 16. Replanning Architecture

Replanning may occur when:

- New evidence changes investigation needs.
- A supported tool becomes unavailable.
- Observations contradict a hypothesis.
- A dependency cannot complete.
- An alternative operation is justified.

Proposed default:

Maximum replanning attempts: 3.

Replanning shall preserve:

- User objective.
- Authorized scope.
- Safety constraints.
- Remaining execution budget.

The agent shall not reset resource
consumption counters during replanning.

## 17. Cancellation Architecture

Cancellation shall be cooperative and
state-aware.

For read-only operations:

- Stop scheduling new operations.
- Cancel active operations where safe.
- Release allocated resources.
- Preserve completed observations.
- Generate available execution summary.

For modification operations:

- Stop additional modifications.
- Reconcile in-flight operations.
- Determine actual external resource state.
- Evaluate authorized recovery requirements.
- Escalate if the state remains uncertain.

Cancellation shall not terminate recovery
in a way that creates additional risk.

## 18. Authorization Revocation

Authorization shall be revalidated
before applicable external operations.

When authorization is revoked:

- Stop new unauthorized operations.
- Suspend pending modifications.
- Record revocation event.
- Preserve permitted execution records.
- Reconcile any in-flight operation.
- Evaluate separately authorized recovery.
- Escalate when intervention is required.

Revoked authorization shall not be bypassed
by a previously approved plan.

## 19. Budget Exhaustion

Execution budgets shall cover:

- Total network requests.
- Crawl pages.
- Crawl depth.
- Operation duration.
- Total execution duration.
- Tool invocations.
- AI calls.
- AI token consumption.
- AI cost.
- Browser resources.

When the applicable budget is exhausted:

- Stop new discretionary operations.
- Preserve collected evidence.
- Record incomplete objectives.
- Generate a partial report where possible.

Required safety reconciliation and authorized
recovery shall use separately defined
bounded safety resources.

Safety resource limits shall be finalized
before enabling modification capabilities.

## 20. Concurrency Control

Execution state updates shall support:

- Optimistic version checks.
- Controlled worker ownership.
- Duplicate event detection.
- Duplicate task handling.
- Atomic budget reservation.
- Resource-level modification protection.

Concurrent workers shall not independently
execute the same privileged operation.

Conflicting modification plans shall be
blocked or coordinated.

## 21. Idempotency

Applicable operations shall have stable
operation identifiers.

Duplicate operation delivery shall not
automatically cause repeated side effects.

Modification adapters shall support:

- Idempotency keys where available.
- Expected current state validation.
- Duplicate operation detection.
- External outcome reconciliation.

Exactly-once external execution shall not
be assumed without supporting guarantees.

## 22. Application Restart Recovery

After application or worker restart:

1. Identify interrupted executions.
2. Retrieve durable checkpoints.
3. Reconcile operation ownership.
4. Validate current authorization.
5. Validate current policies.
6. Validate approval validity.
7. Reconcile uncertain external operations.
8. Resume only eligible operations.
9. Escalate unsafe or ambiguous situations.

Waiting states shall remain durable
across application restarts.

## 23. Recovery Outcome Tracking

Recovery status shall be recorded
separately from execution state.

Proposed recovery statuses:

- NOT_REQUIRED
- REQUIRED
- IN_PROGRESS
- SUCCEEDED
- FAILED
- UNSUPPORTED
- MANUAL_INTERVENTION_REQUIRED

Successful recovery does not establish
successful achievement of the original goal.

## 24. Operation Result Status

Supported operation statuses:

- SUCCESS
- PARTIAL_SUCCESS
- FAILED
- SKIPPED
- BLOCKED
- UNSUPPORTED
- CANCELLED
- AWAITING_APPROVAL

Operation result status shall remain
distinct from execution lifecycle state.

## 25. Read-Only Workflow

Typical execution:

CREATED
-> VALIDATING
-> PLANNING
-> RUNNING
-> INVESTIGATING
-> VERIFYING
-> REPORTING
-> COMPLETED

Investigation may be skipped when
existing observations are sufficient.

No external modification states shall
be entered in READ_ONLY mode.

## 26. Approved Modification Workflow

Typical future execution:

CREATED
-> VALIDATING
-> PLANNING
-> RUNNING
-> INVESTIGATING
-> AWAITING_APPROVAL
-> PREPARING_MODIFICATION
-> MODIFYING
-> VERIFYING
-> REPORTING
-> COMPLETED

This workflow requires implemented
modification capabilities, authorization,
approval and safety prerequisites.

Production modification shall remain
disabled during initial development.

## 27. Failed Verification Workflow

Typical execution:

MODIFYING
-> VERIFYING
-> RECOVERING
-> VERIFYING
-> REPORTING
-> PARTIALLY_COMPLETED

If recovery fails:

RECOVERING
-> ESCALATED

Recovery verification shall assess
whether the expected baseline state
has been restored.

## 28. Approval Rejection Workflow

Typical execution:

AWAITING_APPROVAL
-> REPORTING
-> BLOCKED

If the execution also completed an
independent audit objective, the final
outcome may be PARTIALLY_COMPLETED.

The report shall explicitly distinguish
completed audit work from rejected
modification work.

## 29. Completion Evaluation

Completion shall consider:

- Original user objective.
- Mandatory acceptance criteria.
- Required operation outcomes.
- Required evidence.
- Verification results.
- Unresolved findings.
- Safety conditions.
- Recovery outcomes.
- Report availability.

Final state selection shall be performed
by trusted application logic.

The AI model may propose an assessment
but shall not independently mark an
execution successful.

## 30. Audit Events

Every state transition shall record:

- Transition identifier.
- Execution identifier.
- Previous state.
- New state.
- Triggering event.
- State version.
- Initiating identity reference.
- Applicable policy result.
- Evidence references.
- Concise transition reason.
- Timestamp.

Audit records shall be protected against
unauthorized modification.

Sensitive credentials and private model
reasoning shall not be recorded.

## 31. Workflow Engine Technology

Initial implementation:

Deterministic Python state machine.

Responsibilities:

- Explicit state enumeration.
- Transition table.
- Transition guard validation.
- Structured execution events.
- Unit-tested state transitions.

Advanced implementation candidate:

LangGraph.

Potential responsibilities:

- Conditional agent workflows.
- Evidence-driven investigation loops.
- Durable checkpoints.
- Human interaction waiting.
- Controlled execution resumption.

LangGraph shall not replace trusted
authorization, approval or policy controls.

Persistence and restart behavior shall
be validated before adoption.

## 32. Proposed File Structure

backend/app/workflows/
    states.py
    events.py
    transitions.py
    guards.py
    engine.py
    context.py
    checkpoints.py
    completion.py
    cancellation.py
    retry.py
    recovery.py

backend/app/repositories/
    execution_repository.py
    checkpoint_repository.py

backend/tests/unit/
    test_workflow_states.py
    test_workflow_transitions.py
    test_workflow_guards.py

backend/tests/integration/
    test_execution_lifecycle.py
    test_execution_recovery.py

File names are proposed and may be
refined during implementation.

## 33. Required Test Scenarios

SM-001: Create valid execution.
SM-002: Reject invalid initial request.
SM-003: Reject unauthorized website.
SM-004: Validate execution plan.
SM-005: Execute authorized read-only workflow.
SM-006: Reject invalid state transition.
SM-007: Reject direct transition to modification.
SM-008: Persist user input waiting state.
SM-009: Resume after valid user input.
SM-010: Persist approval waiting state.
SM-011: Reject unauthorized approval.
SM-012: Reject expired approval.
SM-013: Reject changed approved plan.
SM-014: Block modification in read-only mode.
SM-015: Block modification without backup.
SM-016: Execute approved staging modification.
SM-017: Verify successful modification.
SM-018: Detect failed verification.
SM-019: Detect functional regression.
SM-020: Execute authorized recovery.
SM-021: Escalate failed recovery.
SM-022: Handle transient network failure.
SM-023: Stop after retry exhaustion.
SM-024: Stop after replan exhaustion.
SM-025: Stop after budget exhaustion.
SM-026: Cancel read-only execution.
SM-027: Reconcile interrupted modification.
SM-028: Restore durable execution checkpoint.
SM-029: Reject duplicate modification delivery.
SM-030: Reject conflicting state update.
SM-031: Stop after authorization revocation.
SM-032: Preserve partial execution results.
SM-033: Reject invalid terminal state resumption.
SM-034: Prevent fabricated completion.
SM-035: Record complete transition history.

## 34. Requirements Reconciliation

Earlier requirements documents contain
alternative execution state names.

Proposed normalization:

SCANNING -> RUNNING
ANALYZING -> INVESTIGATING
PRIORITIZING -> INVESTIGATING
PREPARING_REMEDIATION -> INVESTIGATING
EXECUTING -> RUNNING or MODIFYING
ROLLING_BACK -> RECOVERING

ROLLED_BACK shall be represented using
recovery outcome metadata and an appropriate
final execution state.

Detailed activities shall be represented
using operation and workflow phase records
rather than unnecessary lifecycle states.

The final transition matrix shall be
reviewed against all requirements before
implementation.

## 35. Approval Status

Draft - Pending architecture review.

This document defines proposed workflow
behavior and execution state management.

It does not establish that persistence,
approval waiting, recovery, cancellation
or autonomous execution are implemented.

Actual functionality shall be demonstrated
through implementation and automated tests.

