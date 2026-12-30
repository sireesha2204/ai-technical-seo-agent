# Low-Level System Design

## 1. Document Information

Project: AI-Powered Autonomous Technical SEO Engineer
Document ID: SEO-ARCH-002
Version: 0.1.0
Status: Draft

Related Documents:

- 01-high-level-design.md
- Requirements specifications
- Agent skills specification
- Agent decision rules
- Permission matrix
- Agent workflows
- Acceptance criteria
- Requirements traceability matrix

## 2. Purpose

Define the internal software components,
class responsibilities, interfaces, methods,
data contracts and execution mechanisms.

The design shall support incremental development,
independent testing and controlled agent execution.

All classes and methods in this document are
proposed implementation contracts.

## 3. Design Principles

- Separation of concerns.
- Single responsibility.
- Dependency inversion.
- Explicit data contracts.
- Composition over unnecessary inheritance.
- Deterministic safety enforcement.
- Evidence-based technical analysis.
- Provider-independent AI integration.
- Bounded autonomous execution.
- Testable components.
- Explicit failure handling.
- Secure defaults.
- Minimal coupling between modules.

## 4. Package Responsibilities

backend/app/api/v1

Responsibilities:
API routers, request handling and response mapping.

backend/app/domain

Responsibilities:
Domain entities, value objects, business rules
and domain-level contracts.

backend/app/schemas

Responsibilities:
Validated input and output schemas.

backend/app/models

Responsibilities:
Persistence models and database mappings.

backend/app/services

Responsibilities:
Application use cases and service coordination.

backend/app/repositories

Responsibilities:
Persistence interfaces and data access.

backend/app/agents/orchestrator

Responsibilities:
Agent lifecycle and execution coordination.

backend/app/agents/planner

Responsibilities:
Goal interpretation and execution planning.

backend/app/agents/reasoning

Responsibilities:
Evidence interpretation, hypothesis evaluation
and next-action proposals.

backend/app/agents/memory

Responsibilities:
Authorized historical context retrieval.

backend/app/agents/guardrails

Responsibilities:
Agent output validation and execution restrictions.

backend/app/workflows

Responsibilities:
Workflow definitions, operation dependencies,
state transitions and execution coordination.

backend/app/skills

Responsibilities:
Reusable technical and intelligent capabilities.

backend/app/tools

Responsibilities:
Registered technical operations and adapters.

backend/app/core

Responsibilities:
Configuration, shared security, permissions,
exceptions and foundational policies.

backend/app/integrations

Responsibilities:
External AI, Google and CMS integrations.

backend/app/infrastructure

Responsibilities:
Database, storage, queues and cache adapters.

backend/app/observability

Responsibilities:
Structured logs, metrics and execution tracing.

backend/app/workers

Responsibilities:
Background execution and scheduled operations.

## 5. Dependency Rules

API routers depend on application services.

Application services depend on domain contracts,
repository interfaces and execution interfaces.

Agent components depend on validated context,
skill contracts and orchestration interfaces.

Skills depend on domain contracts and controlled
tool execution interfaces.

Tools depend on approved infrastructure adapters.

Infrastructure implements domain and application
interfaces.

Domain entities shall not depend on:

- FastAPI.
- React.
- SQLAlchemy implementation details.
- Playwright implementation details.
- Specific AI provider SDKs.

Concrete implementations shall be assembled
through application dependency injection.

Circular dependencies shall be avoided.

## 6. Proposed Application Entry Point

File:

backend/app/main.py

Responsibilities:

- Create FastAPI application.
- Register API routers.
- Configure application lifespan.
- Initialize required dependencies.
- Register exception handlers.
- Configure middleware.
- Expose health endpoints.

Proposed function:

create_app() -> FastAPI

Application initialization shall not automatically
start unauthorized website scans.

## 7. Configuration Components

Proposed class:

AppSettings

Proposed file:

backend/app/core/config.py

Responsibilities:

- Load validated environment configuration.
- Validate required settings.
- Apply secure defaults.
- Reject invalid execution modes.
- Validate execution budget values.
- Protect sensitive configuration values.

Proposed settings groups:

- ApplicationSettings
- DatabaseSettings
- AgentSettings
- CrawlSettings
- SecuritySettings
- LLMSettings
- StorageSettings
- MonitoringSettings

Proposed methods:

load_settings()
validate_configuration()
get_execution_limits()

Initial defaults:

- Execution mode: READ_ONLY.
- Human approval required: true.
- Production changes allowed: false.
- Maximum crawl pages: 100.
- Maximum crawl depth: 3.
- Request timeout: 30 seconds.
- Requests per second per host: 1.
- Respect robots.txt: true.

Additional total execution limits shall be
defined before enabling related operations.

Configuration values shall be enforced by
runtime components, not merely stored.

## 8. API Component Design

Proposed components:

- HealthRouter
- AuthenticationRouter
- WebsiteRouter
- ExecutionRouter
- FindingRouter
- EvidenceRouter
- ApprovalRouter
- ReportRouter
- MonitoringRouter

FastAPI router functions may implement these
responsibilities without controller classes.

Proposed operations:

register_website()
get_website()
create_execution()
get_execution()
cancel_execution()
list_findings()
get_finding()
get_evidence()
submit_approval()
get_report()
configure_monitoring()

API operations shall:

1. Validate request data.
2. Resolve authenticated identity.
3. Validate applicable permissions.
4. Invoke application service.
5. Return validated response.

Privileged business logic shall not be
implemented exclusively in API routers.

## 9. Application Service Design

### 9.1 WebsiteService

Methods:

register_website()
validate_website()
verify_authorization()
get_website_context()
update_configuration()
revoke_authorization()

Responsibilities:

- Website lifecycle management.
- Website scope management.
- Authorization status management.

### 9.2 ExecutionService

Methods:

create_execution()
start_execution()
get_execution_status()
cancel_execution()
resume_execution()
finalize_execution()

Responsibilities:

- Execution lifecycle management.
- Execution record creation.
- Authorized status retrieval.
- Cancellation and resumption coordination.

### 9.3 FindingService

Methods:

create_finding()
validate_finding()
deduplicate_findings()
update_finding_status()
list_findings()

Responsibilities:

- Finding lifecycle management.
- Evidence reference validation.
- Finding status management.

### 9.4 EvidenceService

Methods:

capture_evidence()
validate_evidence()
store_evidence()
retrieve_evidence()
redact_sensitive_data()

Responsibilities:

- Evidence collection.
- Evidence validation.
- Storage coordination.
- Authorized retrieval.

### 9.5 ApprovalService

Methods:

create_approval_request()
approve_request()
reject_request()
validate_approval()
invalidate_approval()
revoke_approval()

Responsibilities:

- Plan-specific approval management.
- Approver authorization validation.
- Approval expiry management.

### 9.6 ReportService

Methods:

build_report_data()
generate_report()
validate_report()
retrieve_report()

Responsibilities:

- Report preparation.
- Result summarization.
- Limitation disclosure.
- Authorized report retrieval.

### 9.7 MonitoringService

Methods:

create_schedule()
update_schedule()
disable_schedule()
run_monitoring_check()
compare_baseline()
generate_alert()

Responsibilities:

- Monitoring lifecycle management.
- Historical comparison.
- Notification coordination.

## 10. Agent Intelligence Components

### 10.1 AgentOrchestrator

Proposed file:

agents/orchestrator/orchestrator.py

Methods:

initialize()
run()
execute_next_step()
handle_result()
evaluate_completion()
pause()
resume()
cancel()

Inputs:

- Execution context.
- Structured goal.
- Available capabilities.
- Execution budget.
- Current workflow state.

Outputs:

- Execution outcome.
- Updated workflow state.
- Decision records.
- Evidence references.

Responsibilities:

- Coordinate agent lifecycle.
- Select applicable workflow.
- Coordinate planning and execution.
- Evaluate next-action proposals.
- Stop or wait when required.

The orchestrator shall not bypass tool
authorization or execution policies.

### 10.2 GoalInterpreter

Proposed file:

agents/planner/goal_interpreter.py

Methods:

interpret()
extract_constraints()
identify_missing_information()
validate_goal()

Inputs:

- Natural language request.
- Authorized website context.
- Supported intent definitions.

Outputs:

- Structured goal.
- User constraints.
- Missing information.
- Supported intent classification.

### 10.3 ContextManager

Proposed file:

agents/memory/context_manager.py

Methods:

load_context()
retrieve_relevant_history()
filter_context()
validate_context_scope()

Responsibilities:

- Retrieve authorized project information.
- Retrieve relevant historical observations.
- Exclude unrelated project information.
- Exclude unnecessary sensitive data.

### 10.4 ExecutionPlanner

Proposed file:

agents/planner/execution_planner.py

Methods:

create_plan()
select_candidate_skills()
resolve_dependencies()
validate_plan()
replan()

Inputs:

- Structured goal.
- Skill registry.
- Tool capabilities.
- Execution limits.
- Authorized context.

Outputs:

- Versioned execution plan.
- Planned operations.
- Operation dependencies.
- Completion criteria.

### 10.5 ReasoningEngine

Proposed file:

agents/reasoning/reasoning_engine.py

Methods:

analyze_evidence()
generate_hypotheses()
evaluate_hypotheses()
recommend_diagnostic_action()
recommend_solution()

Responsibilities:

- Evaluate recorded observations.
- Identify plausible root causes.
- Identify contradictory evidence.
- Recommend bounded diagnostic actions.
- Produce structured assessments.

Unverified hypotheses shall not be recorded
as confirmed technical facts.

### 10.6 DecisionEngine

Proposed file:

agents/reasoning/decision_engine.py

Methods:

evaluate_state()
propose_next_action()
validate_action_proposal()
evaluate_completion()

Supported action categories:

- EXECUTE_TOOL
- CONTINUE
- INVESTIGATE
- REPLAN
- RETRY
- FALLBACK
- ASK_USER
- REQUEST_APPROVAL
- WAIT
- SKIP
- BLOCK
- ESCALATE
- ROLLBACK
- COMPLETE
- PARTIAL_COMPLETE
- CANCEL
- FAIL

The decision engine proposes actions.

The policy engine and workflow engine
determine whether execution is permitted.

## 11. Workflow Components

### 11.1 WorkflowEngine

Proposed file:

workflows/engine.py

Methods:

initialize_workflow()
get_eligible_operations()
execute_operation()
handle_operation_result()
transition_state()
pause_workflow()
resume_workflow()
finalize_workflow()

Responsibilities:

- Coordinate operation dependencies.
- Validate execution state transitions.
- Enforce operation ordering.
- Persist important execution checkpoints.
- Prevent unsupported transitions.

### 11.2 StateManager

Proposed file:

workflows/state_manager.py

Methods:

create_state()
load_state()
save_state()
validate_transition()
record_checkpoint()
reconcile_state()

Responsibilities:

- Manage persistent execution state.
- Support authorized resumption.
- Detect stale or conflicting state updates.
- Preserve completed operation outcomes.

State updates shall use appropriate transaction
and concurrency controls.

The canonical state enumeration shall be
finalized during workflow state machine design.

### 11.3 RetryController

Proposed file:

workflows/retry_controller.py

Methods:

classify_failure()
is_retry_allowed()
calculate_retry_delay()
record_retry()
select_fallback()

Responsibilities:

- Bounded retry management.
- Temporary failure classification.
- Supported fallback selection.

Uncertain modification outcomes shall be
reconciled before retry.

## 12. Policy and Safety Components

### 12.1 PolicyEngine

Proposed file:

core/permissions/policy_engine.py

Methods:

authorize_operation()
validate_identity()
validate_project_scope()
validate_website_scope()
validate_execution_mode()
validate_tool_permission()
validate_approval_requirement()

Inputs:

- Execution context.
- Requested operation.
- Tool declaration.
- Resource scope.
- Applicable policies.

Output:

PolicyDecision containing:

- Allowed or denied.
- Applicable policy identifiers.
- Reason code.
- Required prerequisites.
- Approval requirement.

The policy engine shall deny operations
when mandatory authorization is absent.

### 12.2 NetworkPolicy

Proposed file:

core/security/network_policy.py

Methods:

validate_url()
validate_protocol()
validate_hostname()
validate_resolved_address()
validate_redirect()
validate_browser_request()

Responsibilities:

- Block prohibited network destinations.
- Prevent unauthorized network access.
- Validate redirects.
- Apply destination scope restrictions.
- Protect against DNS rebinding and SSRF.

Network enforcement shall apply at the
actual connection boundary.

URL validation alone is not sufficient.

Browser subrequests and external integrations
shall use appropriate network isolation
and destination enforcement.

### 12.3 BudgetManager

Proposed file:

agents/guardrails/budget_manager.py

Methods:

initialize_budget()
check_remaining_budget()
reserve_budget()
record_usage()
release_reservation()
is_exhausted()

Tracked resources:

- Crawl page count.
- Crawl depth.
- Network request count.
- Tool invocation count.
- Execution duration.
- Diagnostic iterations.
- Replanning attempts.
- AI token usage.
- AI cost where available.
- Browser execution resources.

Budget reservations shall be concurrency-safe
when multiple operations execute simultaneously.

### 12.4 AgentOutputValidator

Proposed file:

agents/guardrails/output_validator.py

Methods:

validate_goal_output()
validate_plan_output()
validate_decision_output()
validate_tool_arguments()
validate_evidence_references()

Responsibilities:

- Validate AI output schemas.
- Reject unknown tool identifiers.
- Reject unsupported action categories.
- Reject invalid argument values.
- Prevent untrusted content from becoming
  executable authorization.

## 13. Skill Architecture

### 13.1 SkillContract

Proposed file:

skills/base.py

Required skill properties:

- Skill ID.
- Name.
- Version.
- Description.
- Input schema.
- Output schema.
- Required permissions.
- Supported execution modes.
- Required tool capabilities.
- Applicable execution limits.

Proposed methods:

validate_input()
execute()
validate_output()

Every skill shall return a structured result.

Skills shall invoke external operations through
the controlled tool execution interface.

### 13.2 SkillRegistry

Proposed file:

skills/registry.py

Methods:

register_skill()
get_skill()
list_skills()
find_eligible_skills()
validate_registration()

The registry shall contain explicitly registered
skill implementations.

The agent shall not dynamically execute arbitrary
Python classes supplied by an AI response.

### 13.3 Skill Implementation Mapping

SK-001: GoalInterpreter
SK-002: ContextManager
SK-003: ExecutionPlanner
SK-004: ToolSelector
SK-005: DiscoverySkill
SK-006: CrawlingSkill
SK-007: CrawlabilitySkill
SK-008: IndexabilitySkill
SK-009: OnPageSkill
SK-010: PerformanceSkill
SK-011: LinkAnalysisSkill
SK-012: StructuredDataSkill
SK-013: SecurityAnalysisSkill
SK-014: EvidenceService
SK-015: RootCauseSkill
SK-016: PrioritizationSkill
SK-017: RiskAssessmentSkill
SK-018: SolutionGenerationSkill
SK-019: ApprovalService
SK-020: RemediationSkill
SK-021: BackupService
SK-022: RecoveryService
SK-023: VerificationSkill
SK-024: RegressionSkill
SK-025: ReportService
SK-026: MonitoringService
SK-027: ContextManager
SK-028: HistoricalLearningService
SK-029: FailureRecoveryController
SK-030: PolicyEngine
SK-031: BudgetManager
SK-032: AgentOrchestrator

These are logical ownership mappings.

Some capabilities are application services or
cross-cutting controls rather than independently
invocable technical skill classes.

Mandatory safety controls shall not depend on
the agent voluntarily selecting a skill.

## 14. Tool Architecture

### 14.1 ToolContract

Proposed file:

tools/base.py

Required tool properties:

- Tool ID.
- Name.
- Version.
- Input schema.
- Output schema.
- Side-effect classification.
- Required permissions.
- Supported execution modes.
- Timeout policy.
- Retry policy.
- Resource requirements.

Proposed methods:

validate_input()
execute()
validate_output()

### 14.2 ToolRegistry

Proposed file:

tools/registry/tool_registry.py

Methods:

register_tool()
get_tool()
list_tools()
find_eligible_tools()

Only registered tools shall be executable.

### 14.3 ToolExecutor

Proposed file:

tools/registry/tool_executor.py

Methods:

prepare_execution()
authorize_execution()
reserve_resources()
execute_tool()
validate_result()
record_execution()

Execution sequence:

1. Resolve registered tool.
2. Validate input schema.
3. Validate execution context.
4. Validate tool permissions.
5. Validate network or resource scope.
6. Validate approval when applicable.
7. Reserve execution budget.
8. Execute within configured limits.
9. Validate returned result.
10. Record observations and resource usage.
11. Return structured outcome.

Tool adapters shall independently enforce
applicable connection and modification boundaries.

### 14.4 HttpTool

Proposed file:

tools/http/http_client.py

Methods:

fetch()
fetch_headers()
validate_destination()
process_redirect()
close()

Responsibilities:

- Controlled HTTP requests.
- Response size enforcement.
- Timeout enforcement.
- Redirect validation.
- Rate limit enforcement.

### 14.5 BrowserTool

Proposed file:

tools/browser/browser_client.py

Methods:

open_page()
inspect_dom()
collect_network_observations()
collect_console_observations()
capture_screenshot()
close_context()

Responsibilities:

- Isolated browser execution.
- Bounded page rendering.
- DOM and network observation.
- Authorized screenshot collection.

### 14.6 HtmlParserTool

Proposed file:

tools/parsers/html_parser.py

Methods:

parse_html()
extract_title()
extract_meta_tags()
extract_headings()
extract_links()
extract_images()
extract_canonical()
extract_structured_data()

### 14.7 XmlParserTool

Proposed file:

tools/parsers/xml_parser.py

Methods:

parse_sitemap()
parse_sitemap_index()
extract_urls()

XML parsing shall disable unsafe external entity
resolution and enforce resource limits.

### 14.8 LighthouseTool

Proposed file:

tools/browser/lighthouse_runner.py

Methods:

run_audit()
validate_audit_configuration()
parse_audit_result()
extract_metrics()

The adapter shall use controlled executable
arguments rather than unrestricted shell commands.

## 15. Core Technical Skill Design

### 15.1 DiscoverySkill

Methods:

discover_robots()
discover_sitemaps()
discover_internal_links()
normalize_targets()
build_url_inventory()

Output:

Eligible URL inventory and discovery evidence.

### 15.2 CrawlingSkill

Methods:

initialize_queue()
select_next_url()
fetch_page()
process_response()
extract_resources()
update_queue()
finalize_crawl()

Output:

Crawl observations and crawl statistics.

### 15.3 CrawlabilitySkill

Methods:

analyze_robots()
analyze_sitemap_accessibility()
analyze_redirects()
analyze_crawl_depth()
identify_orphan_candidates()

Output:

Crawlability findings.

### 15.4 IndexabilitySkill

Methods:

analyze_meta_robots()
analyze_x_robots_tag()
analyze_canonical()
analyze_hreflang()
evaluate_indexability_signals()

Output:

Indexability observations and findings.

Actual search engine indexing status requires
appropriate external evidence.

### 15.5 OnPageSkill

Methods:

analyze_titles()
analyze_meta_descriptions()
analyze_headings()
analyze_image_attributes()
identify_duplicate_metadata()

Output:

On-page technical findings.

### 15.6 PerformanceSkill

Methods:

collect_baseline()
analyze_lcp()
analyze_cls()
analyze_available_inp()
analyze_resource_loading()
analyze_image_delivery()
compare_measurements()

Output:

Performance measurements and evidence.

### 15.7 LinkAnalysisSkill

Methods:

classify_links()
validate_link_targets()
detect_broken_links()
detect_redirected_links()
build_link_observations()

Output:

Link observations and findings.

### 15.8 StructuredDataSkill

Methods:

extract_schema()
validate_json_ld()
validate_supported_properties()
classify_validation_results()

Output:

Structured data findings.

### 15.9 SecurityAnalysisSkill

Methods:

check_https()
check_certificate()
check_mixed_content()
inspect_security_headers()

Output:

Non-invasive technical security observations.

## 16. Intelligent Analysis Components

### RootCauseSkill

Methods:

collect_related_evidence()
generate_candidate_causes()
select_diagnostic_checks()
evaluate_causes()
classify_confidence()

### PrioritizationSkill

Methods:

evaluate_severity()
evaluate_affected_scope()
evaluate_business_impact()
evaluate_dependencies()
assign_priority()

### RiskAssessmentSkill

Methods:

classify_change_risk()
identify_affected_resources()
identify_required_safeguards()

### SolutionGenerationSkill

Methods:

generate_candidates()
evaluate_compatibility()
compare_alternatives()
prepare_remediation_plan()

Issue priority and modification risk shall
remain separate classifications.

## 17. Controlled Remediation Components

These components belong to later release phases.

### RemediationService

Methods:

create_plan()
validate_plan()
prepare_execution()
execute_approved_plan()
record_modification_result()

### BackupService

Methods:

identify_backup_scope()
create_backup()
validate_backup()
retrieve_backup_reference()

### VerificationService

Methods:

capture_baseline()
repeat_technical_checks()
compare_results()
evaluate_acceptance()

### RegressionService

Methods:

compare_visual_state()
validate_navigation()
validate_supported_interactions()
inspect_new_errors()

### RecoveryService

Methods:

evaluate_recovery_requirement()
validate_recovery_authorization()
detect_concurrent_changes()
execute_supported_rollback()
verify_restoration()

No modification component shall be enabled
before applicable approval, backup, verification
and recovery controls are implemented.

## 18. Core Data Contracts

### 18.1 ExecutionContext

Proposed fields:

- execution_id
- project_id
- website_id
- initiating_identity_id
- service_identity_id
- execution_mode
- authorization_reference
- policy_version
- budget_reference
- correlation_id

Authorization context shall be resolved by
trusted backend components.

AI-generated identity or permission claims
shall not be accepted as authorization.

### 18.2 StructuredGoal

Proposed fields:

- goal_id
- intent
- website_id
- requested_scope
- objectives
- constraints
- expected_outcomes
- requested_execution_mode
- missing_information

### 18.3 ExecutionPlan

Proposed fields:

- plan_id
- version
- execution_id
- goal_id
- operations
- dependencies
- completion_criteria
- estimated_resources
- risk_assessment
- status

### 18.4 PlannedOperation

Proposed fields:

- operation_id
- skill_id
- tool_id when applicable
- validated_arguments
- dependency_ids
- timeout
- retry_policy
- expected_output
- required_permissions
- side_effect_classification

### 18.5 ToolResult

Proposed fields:

- invocation_id
- tool_id
- status
- observations
- evidence_references
- resource_usage
- error
- started_at
- completed_at

### 18.6 SkillResult

Proposed fields:

- skill_id
- execution_id
- status
- findings
- evidence_references
- warnings
- limitations
- resource_usage
- error

### 18.7 TechnicalFinding

Proposed fields:

- finding_id
- project_id
- website_id
- execution_id
- rule_id
- category
- title
- description
- affected_resources
- evidence_references
- confidence
- severity
- priority
- root_cause_assessment
- recommendation
- status

### 18.8 DecisionRecord

Proposed fields:

- decision_id
- execution_id
- current_state
- proposed_action
- selected_action
- decision_rule_ids
- evidence_references
- confidence
- concise_rationale
- policy_result
- timestamp

Private model reasoning shall not be required.

### 18.9 RemediationPlan

Proposed fields:

- remediation_plan_id
- version
- finding_ids
- target_environment
- affected_resources
- proposed_changes
- expected_current_state
- risk_classification
- required_permissions
- backup_requirements
- recovery_procedure
- verification_criteria
- approval_reference

### 18.10 ErrorDetail

Proposed fields:

- error_code
- category
- safe_message
- retryable
- operation_id
- correlation_id
- occurred_at

Sensitive internal exception details shall not
be exposed to unauthorized users.

## 19. Result Status Contract

Operation result statuses:

- SUCCESS
- PARTIAL_SUCCESS
- FAILED
- SKIPPED
- BLOCKED
- UNSUPPORTED
- CANCELLED
- AWAITING_APPROVAL

Operation result statuses are distinct from
workflow execution states.

Every result shall contain enough information
for the workflow to evaluate the next action.

## 20. Repository Interfaces

Proposed repositories:

- UserRepository
- ProjectRepository
- WebsiteRepository
- ExecutionRepository
- PlanRepository
- FindingRepository
- EvidenceRepository
- ApprovalRepository
- ReportRepository
- MonitoringRepository
- AuditRepository

Common operations where applicable:

get_by_id()
create()
update()
list_by_project()

Repository methods shall enforce appropriate
project and resource scope.

Transactions shall be coordinated through
application-level transaction boundaries.

## 21. LLM Provider Interface

Proposed file:

integrations/llm/provider.py

Proposed interface:

LLMProvider

Methods:

generate_structured_response()
get_usage()
validate_configuration()

Responsibilities:

- Accept controlled prompt inputs.
- Request structured model output.
- Record provider usage.
- Apply timeouts.
- Handle supported provider errors.

The provider shall not directly invoke
privileged application operations.

Provider responses shall be treated as
untrusted proposals requiring validation.

## 22. Error Handling Design

Proposed exception categories:

- ValidationError
- AuthorizationError
- NetworkPolicyError
- BudgetExceededError
- ToolExecutionError
- SkillExecutionError
- ProviderError
- InvalidAgentOutputError
- WorkflowTransitionError
- ApprovalRequiredError
- ApprovalInvalidError
- BackupValidationError
- VerificationError
- RecoveryError
- ResourceConflictError

Exceptions shall be mapped to structured
operation outcomes or safe API responses.

Unexpected failures shall preserve available
execution evidence where possible.

## 23. Concurrency and Execution Safety

The implementation shall consider:

- Concurrent audit executions.
- Per-host request limits.
- Shared execution budget reservations.
- Duplicate operation prevention.
- Execution state versioning.
- Concurrent approval changes.
- Concurrent website modifications.
- Cancellation during active operations.
- Worker interruption and recovery.

Modification execution shall use suitable
resource locking, version checks and
idempotency mechanisms where supported.

A database transaction alone cannot guarantee
atomicity across an external CMS operation.

External modification outcomes shall therefore
support reconciliation and authorized recovery.

## 24. Logging and Observability Design

Proposed components:

- StructuredLogger
- ExecutionTracer
- MetricsCollector
- AuditEventRecorder

Recorded information:

- Execution ID.
- Operation ID.
- Tool ID.
- Skill ID.
- Duration.
- Outcome.
- Resource usage.
- Policy decision.
- Error category.

Logs shall exclude credentials and unnecessary
sensitive website content.

## 25. Testing Design

Each component shall support independent testing.

Unit tests:

- Goal validation.
- URL normalization.
- HTML parsing.
- XML parsing.
- Technical check rules.
- Permission evaluation.
- Budget calculation.
- State transition validation.

Integration tests:

- API and service interaction.
- Repository persistence.
- Controlled HTTP execution.
- Browser execution.
- Evidence storage.
- Workflow persistence.

Contract tests:

- Skill input and output schemas.
- Tool input and output schemas.
- LLM provider interfaces.
- CMS adapter interfaces.

Security tests:

- Unauthorized resource access.
- SSRF protection.
- Prompt injection handling.
- Approval bypass prevention.
- Cross-project isolation.
- Budget bypass prevention.

Agent evaluation tests:

- Goal interpretation.
- Plan selection.
- Diagnostic reasoning.
- Tool selection.
- Decision correctness.
- Evidence grounding.

## 26. Initial Implementation Order

Stage 1:

- Application entry point.
- Configuration.
- Health endpoints.
- Exception handling.
- Dependency injection.

Stage 2:

- Domain contracts.
- Execution context.
- Policy interfaces.
- Network safety controls.
- Budget interfaces.

Stage 3:

- Tool contracts.
- Tool registry.
- Tool executor.
- Controlled HTTP client.
- HTML and XML parsers.

Stage 4:

- Skill contracts.
- Skill registry.
- Website discovery.
- Website crawling.
- Technical SEO checks.

Stage 5:

- Persistence.
- Evidence management.
- Finding management.
- Basic workflow execution.
- Read-only reporting.

Stage 6:

- LLM provider adapter.
- Goal interpreter.
- Execution planner.
- Reasoning engine.
- Advanced orchestration.

Stage 7:

- Controlled remediation.
- Approval management.
- Verification.
- Recovery.

Stage 8:

- Monitoring.
- Historical context.
- Operational optimization.

The implementation order may be refined to
respect dependencies and release acceptance gates.

No external website operation shall be enabled
before its mandatory safety controls are available.

## 27. Approval Status

Draft - Pending architecture review.

The proposed classes, methods, contracts and
file paths represent design specifications.

They are not implemented application code.

Detailed database, API, workflow, security
and agent contracts shall be finalized in
their respective architecture documents.

