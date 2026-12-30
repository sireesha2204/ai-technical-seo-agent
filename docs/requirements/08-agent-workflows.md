# Agent Workflows Specification

## 1. Document Information

Project: AI-Powered Autonomous Technical SEO Engineer
Version: 0.1.0
Status: Draft

Related Documents:
- 01-BRD.md
- 02-SRS.md
- 03-functional-requirements.md
- 04-non-functional-requirements.md
- 05-agent-skills.md
- 06-agent-decision-rules.md
- 07-permission-matrix.md

## 2. Purpose

Define the end-to-end operational workflows of
the AI Technical SEO Engineer.

The agent shall coordinate reusable skills,
registered tools, decision rules, evidence,
permissions and execution state to achieve
authorized user objectives.

The agent shall minimize unnecessary user
interaction without bypassing safety requirements.

## 3. Common Workflow Contract

Every workflow shall define:

- Workflow ID
- Workflow name
- Workflow version
- Trigger
- Required inputs
- Required permissions
- Preconditions
- Participating skills
- Registered tools
- Execution steps
- Decision points
- Alternative paths
- Failure handling
- Expected outputs
- Completion criteria
- Audit requirements
- Automated tests

## 4. Common Workflow Lifecycle

1. Receive workflow request.
2. Validate inputs.
3. Validate authorization.
4. Initialize execution state.
5. Check prerequisites.
6. Select eligible skills.
7. Execute permitted operations.
8. Collect and validate evidence.
9. Evaluate operation results.
10. Select the next permitted action.
11. Persist execution state.
12. Evaluate completion conditions.
13. Generate workflow outcome.

Safety and execution budget checks shall apply
throughout the workflow lifecycle.

## WF-001: Website Registration

Trigger:
User registers a new website.

Inputs:
Website URL, project information and user identity.

Related Skills:
SK-001, SK-002, SK-030.

Execution Flow:

1. Receive website URL.
2. Validate URL format.
3. Validate supported protocol.
4. Validate network destination.
5. Check project permissions.
6. Check existing website registrations.
7. Create website registration record.
8. Establish authorized website scope.
9. Validate the selected authorization method.
10. Record granted capabilities.
11. Configure initial crawl limits.
12. Set default execution mode to READ_ONLY.
13. Record registration outcome.

Decision Points:

- Invalid URL: reject registration.
- Duplicate website: reuse authorized registration.
- Missing authorization: mark verification pending.
- Prohibited destination: block network access.
- Valid authorization: enable permitted operations.

Output:
Website ID, authorization status, authorized
scope and available capabilities.

Completion Criteria:
Website registration and authorization state
are recorded correctly.

## WF-002: Goal Understanding

Trigger:
User submits a natural language request.

Inputs:
User request, website ID and project context.

Related Skills:
SK-001, SK-002, SK-027.

Execution Flow:

1. Receive user request.
2. Identify target website.
3. Retrieve authorized project context.
4. Identify user intention.
5. Identify requested SEO categories.
6. Identify desired outcome.
7. Identify constraints.
8. Identify required execution mode.
9. Identify essential missing information.
10. Apply safe defaults where appropriate.
11. Create structured goal.
12. Validate goal schema.

Decision Points:

- Clear goal: continue to planning.
- Missing essential information: ask user.
- Unsupported objective: explain limitation.
- Modification request: require applicable
  authorization and approval later.

Output:
Structured goal, constraints and expected outcome.

Completion Criteria:
Goal is sufficiently clear for safe planning.

## WF-003: Intelligent Execution Planning

Trigger:
A validated structured goal is available.

Inputs:
Goal, website context, skill registry and budgets.

Related Skills:
SK-003, SK-004, SK-017, SK-031, SK-032.

Execution Flow:

1. Identify relevant skill categories.
2. Identify required technical operations.
3. Determine operation dependencies.
4. Select registered tools.
5. Identify required evidence.
6. Evaluate preliminary risks.
7. Estimate execution resources.
8. Define completion conditions.
9. Define alternative execution paths.
10. Validate permissions and budgets.
11. Create versioned execution plan.
12. Initialize workflow state.

Decision Points:

- Required tool unavailable: select supported fallback.
- Budget insufficient: reduce scope or request adjustment.
- Unsupported operation: mark unsupported.
- Unsafe plan: reject or revise.

Output:
Validated execution plan and workflow state.

Completion Criteria:
Plan contains executable operations within
authorized scope and configured limits.

## WF-004: Website Discovery

Trigger:
Execution plan requires URL discovery.

Inputs:
Website URL, authorized domain scope and limits.

Related Skills:
SK-005, SK-014, SK-030, SK-031.

Execution Flow:

1. Validate website authorization.
2. Retrieve robots.txt safely.
3. Parse applicable crawler directives.
4. Discover sitemap references.
5. Retrieve permitted XML sitemaps.
6. Parse sitemap indexes within recursion limits.
7. Extract sitemap URLs.
8. Retrieve permitted seed pages.
9. Discover internal links.
10. Normalize URLs without changing their meaning.
11. Remove duplicate URLs.
12. Exclude prohibited destinations.
13. Apply discovery limits.
14. Create initial crawl queue.

Decision Points:

- Sitemap unavailable: use permitted link discovery.
- Robots restriction: skip prohibited targets.
- Unauthorized destination: exclude URL.
- Discovery limit reached: preserve partial inventory.

Output:
URL inventory, discovery sources,
excluded URLs and crawl queue.

Completion Criteria:
A bounded and authorized crawl queue is available.

## WF-005: Website Crawling

Trigger:
Validated crawl targets are available.

Inputs:
Crawl queue, network policy and crawl limits.

Related Skills:
SK-006, SK-014, SK-029, SK-030, SK-031.

Execution Flow:

1. Select next eligible URL.
2. Validate destination.
3. Validate robots policy.
4. Validate request budget.
5. Apply rate and concurrency limits.
6. Retrieve HTTP response.
7. Record status code and response headers.
8. Validate redirect destinations.
9. Collect permitted HTML content.
10. Extract page links and resources.
11. Render selected pages when required.
12. Record response duration.
13. Store technical evidence.
14. Update discovered URL queue.
15. Update crawl progress.
16. Repeat within configured limits.
17. Finalize crawl results.

Decision Points:

- HTTP 200: process supported content.
- HTTP 3xx: validate and follow permitted redirect.
- HTTP 404: record observed missing resource.
- HTTP 429: respect applicable retry instructions.
- HTTP 5xx: evaluate bounded retry eligibility.
- Timeout: retry eligible operation within limits.
- Server distress: pause or stop crawling.
- Cancellation: stop scheduling new requests.

Output:
Crawl records, HTTP observations, HTML evidence,
resource inventory and crawl statistics.

Completion Criteria:
Eligible crawl targets are processed or
execution limits are reached and disclosed.

## WF-006: Technical SEO Audit

Trigger:
Required crawl evidence is available.

Inputs:
Crawl records, page evidence and audit scope.

Related Skills:
SK-007 through SK-014.

Execution Flow:

1. Validate available crawl evidence.
2. Analyze robots.txt directives.
3. Analyze sitemap configuration.
4. Analyze HTTP status codes.
5. Analyze redirect chains and loops.
6. Analyze indexability signals.
7. Analyze canonical references.
8. Analyze duplicate content candidates.
9. Analyze hreflang implementation.
10. Analyze titles and meta descriptions.
11. Analyze headings and image alt attributes.
12. Analyze internal and external links.
13. Analyze crawl depth.
14. Analyze orphan page candidates.
15. Analyze supported structured data.
16. Analyze HTTPS and mixed content.
17. Analyze available performance observations.
18. Validate technical findings.
19. Remove duplicate findings.
20. Record affected URLs and evidence.
21. Classify findings by confidence.
22. Record unavailable or skipped checks.

Decision Points:

- Sufficient evidence: confirmed finding.
- Incomplete evidence: suspected finding.
- Intentional configuration: evaluate context.
- Unsupported check: mark unavailable.
- No issue observed: report tested scope only.

Output:
Structured technical findings and evidence.

Completion Criteria:
All applicable checks have an explicit result
and evidence references where available.

## WF-007: Performance Investigation

Trigger:
Performance audit is requested or a performance
issue requires additional investigation.

Inputs:
Target URLs, device profile and test configuration.

Related Skills:
SK-010, SK-014, SK-015.

Execution Flow:

1. Validate target URLs.
2. Select supported measurement tools.
3. Define mobile or desktop test profile.
4. Capture laboratory performance baseline.
5. Retrieve available field data.
6. Identify LCP element.
7. Analyze LCP loading phases.
8. Analyze available INP observations.
9. Analyze CLS contributors.
10. Inspect server response duration.
11. Inspect resource loading waterfall.
12. Inspect render-blocking CSS and JavaScript.
13. Inspect image dimensions and formats.
14. Inspect image loading priority.
15. Inspect lazy loading and preload behavior.
16. Inspect font loading.
17. Inspect caching and compression.
18. Inspect third-party resource impact.
19. Repeat measurements when necessary.
20. Record probable performance causes.

Decision Points:

- Field data unavailable: disclose limitation.
- Inconsistent measurements: repeat within budget.
- Delayed LCP resource discovery: investigate
  how the resource becomes available to the browser.
- Slow server response: investigate available
  server timing and response evidence.
- Layout shifts: investigate affected elements.

Output:
Performance baseline, measurement settings,
resource evidence and investigation candidates.

Completion Criteria:
Available performance findings are supported
by recorded observations.

## WF-008: Root Cause Investigation

Trigger:
A technical finding requires causal investigation.

Inputs:
Finding, evidence and website context.

Related Skills:
SK-014, SK-015, SK-004, SK-031.

Execution Flow:

1. Understand observed technical symptom.
2. Retrieve supporting evidence.
3. Identify plausible causes.
4. Identify alternative explanations.
5. Select diagnostic checks.
6. Validate diagnostic permissions.
7. Execute permitted diagnostic tools.
8. Collect additional observations.
9. Compare evidence against hypotheses.
10. Reject contradicted hypotheses.
11. Evaluate remaining uncertainty.
12. Assign confidence classification.
13. Record probable or confirmed cause.

Decision Points:

- Evidence sufficient: record supported cause.
- Evidence insufficient: investigate further.
- Conflicting evidence: evaluate alternatives.
- Diagnostic budget exhausted: report uncertainty.
- Required access unavailable: request essential access
  or report the investigation limitation.

Output:
Root cause assessment, confidence,
evidence references and unresolved questions.

Completion Criteria:
Cause is supported by evidence or explicitly
reported as unresolved.

## WF-009: Issue Prioritization

Trigger:
Validated technical findings are available.

Inputs:
Findings, affected scope and business context.

Related Skills:
SK-016, SK-017.

Execution Flow:

1. Evaluate technical severity.
2. Evaluate affected page scope.
3. Evaluate business relevance.
4. Evaluate user experience impact.
5. Evaluate potential search visibility impact.
6. Evaluate evidence confidence.
7. Estimate remediation effort.
8. Identify shared root causes.
9. Identify change dependencies.
10. Evaluate modification risks.
11. Assign issue priority.
12. Prepare ordered remediation backlog.

Priority Categories:

- P0 Critical
- P1 High
- P2 Medium
- P3 Low
- P4 Informational

Decision Points:

- Low confidence: prioritize investigation.
- Shared cause: consider common remediation.
- Dependent issue: respect prerequisite order.
- High-risk change: require additional review.

Output:
Prioritized findings and priority explanations.

Completion Criteria:
Each actionable finding has a documented
priority and supporting rationale.

## WF-010: Solution Preparation

Trigger:
An actionable finding requires a solution.

Inputs:
Finding, root cause, website technology and risk.

Related Skills:
SK-017, SK-018, SK-030.

Execution Flow:

1. Review validated finding.
2. Review root cause assessment.
3. Identify possible solutions.
4. Validate website technology compatibility.
5. Compare effectiveness and risks.
6. Select suitable minimal change.
7. Identify exact affected resources.
8. Record proposed before-and-after values.
9. Identify required permissions.
10. Identify backup requirements.
11. Define recovery procedure.
12. Define verification criteria.
13. Define regression tests.
14. Create versioned remediation plan.

Decision Points:

- Unsupported adapter: recommendation only.
- Unacceptable risk: evaluate alternative solution.
- Insufficient evidence: return to investigation.
- Read-only execution: report recommendations.
- Modification requested: proceed to approval.

Output:
Versioned remediation plan and risk assessment.

Completion Criteria:
Proposed solution is sufficiently detailed
for authorized review.

## WF-011: Approval Management

Trigger:
A proposed website modification requires approval.

Inputs:
Remediation plan and authorized user information.

Related Skills:
SK-019, SK-030.

Execution Flow:

1. Validate plan version.
2. Validate website modification capability.
3. Identify authorized approver.
4. Present technical issue and evidence.
5. Present exact proposed changes.
6. Present affected resources.
7. Present risks and expected outcomes.
8. Present backup and recovery procedure.
9. Present verification criteria.
10. Create approval request.
11. Persist waiting state.
12. Receive approval decision.
13. Validate approver permissions.
14. Validate plan scope and expiry.
15. Record approval outcome.

Decision Points:

- Approved: continue to safety prerequisites.
- Rejected: do not modify website.
- Expired: require renewed approval.
- Plan changed: invalidate previous approval.
- Permissions revoked: block execution.

Output:
Approval record and validity status.

Completion Criteria:
Approval is valid, rejected, expired or otherwise
resolved with an explicit status.

## WF-012: Backup and Staging Validation

Trigger:
A supported modification is authorized.

Inputs:
Approved plan, affected resources and environments.

Related Skills:
SK-017, SK-021, SK-023, SK-024, SK-030.

Execution Flow:

1. Validate approved change scope.
2. Identify required staging environment.
3. Validate staging authorization.
4. Capture staging baseline.
5. Create required staging backup.
6. Verify staging recovery readiness.
7. Apply separately authorized staging change.
8. Execute staging verification tests.
9. Execute staging regression tests.
10. Evaluate staging results.
11. Validate production authorization when applicable.
12. Capture current production baseline.
13. Create required production backup.
14. Validate backup availability.
15. Validate recovery readiness.
16. Record safety gate results.

Decision Points:

- Required staging unavailable: block modification.
- Staging verification fails: investigate or recover.
- Required backup unavailable: block modification.
- Recovery procedure unsupported: block modification.
- All applicable safety gates pass: continue.

Output:
Baseline evidence, backup references,
staging results and safety gate status.

Completion Criteria:
All required prerequisites for the specific
target environment are satisfied.

## WF-013: Controlled Remediation

Trigger:
Applicable approval and safety gates have passed.

Inputs:
Approved plan, current state and backup references.

Related Skills:
SK-020, SK-030, SK-031.

Execution Flow:

1. Revalidate initiating user authorization.
2. Revalidate website authorization.
3. Revalidate approved plan version.
4. Revalidate approval expiry.
5. Revalidate execution mode.
6. Validate current website state.
7. Validate required backups.
8. Validate recovery readiness.
9. Validate execution budget.
10. Select registered modification adapter.
11. Validate exact modification arguments.
12. Create modification execution record.
13. Execute approved operation.
14. Record affected resources.
15. Record observed modification result.
16. Prevent duplicate execution.
17. Transfer execution to verification.

Decision Points:

- Production disabled: block production changes.
- Current state changed: reassess plan.
- Approval invalid: stop execution.
- Unsupported operation: block execution.
- Uncertain result: inspect state before retrying.
- Unexpected changes: stop and evaluate recovery.

Output:
Modification status, affected resources
and before-and-after configuration evidence.

Completion Criteria:
Approved operation has a recorded execution outcome.

Modification execution alone does not prove
that the original SEO issue has been resolved.

## WF-014: Result Verification

Trigger:
A supported modification has completed.

Inputs:
Baseline evidence, modification result
and acceptance criteria.

Related Skills:
SK-023, SK-014.

Execution Flow:

1. Identify relevant original technical checks.
2. Validate measurement configuration.
3. Re-scan affected pages.
4. Re-run relevant technical checks.
5. Verify expected configuration changes.
6. Collect post-change evidence.
7. Compare baseline and current results.
8. Evaluate acceptance criteria.
9. Record remaining issues.
10. Assign verification status.

Decision Points:

- Target achieved: continue to regression testing.
- Target not achieved: investigate further.
- Measurements incomparable: repeat or disclose.
- Evidence unavailable: mark verification incomplete.
- Unexpected impact: evaluate recovery.

Output:
Verification results and comparison evidence.

Completion Criteria:
Technical outcome is verified, failed or
explicitly marked inconclusive.

## WF-015: Regression Testing

Trigger:
A website modification requires safety verification.

Inputs:
Baseline observations, affected resources
and regression test scope.

Related Skills:
SK-024, SK-023.

Execution Flow:

1. Identify affected pages and components.
2. Capture current page screenshots.
3. Compare relevant visual appearance.
4. Test affected navigation.
5. Test relevant interactive components.
6. Test supported forms using safe test data
   in authorized test environments.
7. Test mobile and desktop layouts.
8. Inspect browser console errors.
9. Inspect network failures.
10. Check for newly introduced SEO issues.
11. Compare results against baseline.
12. Record regression status.

Decision Points:

- Required checks pass: accept verified change.
- Functional regression: stop further modifications.
- Visual regression: evaluate recovery requirements.
- Dynamic content differences: investigate context.
- Missing required test coverage: do not claim
  complete regression verification.

Output:
Regression findings and change acceptance status.

Completion Criteria:
Required checks have explicit recorded outcomes.

## WF-016: Rollback and Recovery

Trigger:
A modification fails or introduces an unacceptable
regression requiring recovery.

Inputs:
Failed change record, recovery plan and backup.

Related Skills:
SK-022, SK-029, SK-030.

Execution Flow:

1. Stop affected modification workflow.
2. Record failure and current website state.
3. Identify affected resources.
4. Retrieve approved recovery procedure.
5. Validate recovery authorization.
6. Validate backup references.
7. Detect unrelated concurrent changes.
8. Select supported recovery operation.
9. Restore authorized affected resources.
10. Verify restored configuration.
11. Re-run required functional checks.
12. Record recovery result.
13. Notify authorized users.

Decision Points:

- Recovery authorization unavailable: escalate.
- Backup invalid: escalate.
- Concurrent unrelated changes: avoid overwrite.
- Recovery successful: record restored state.
- Recovery unsuccessful: stop automation and escalate.

Output:
Recovery outcome, restored resources,
verification evidence and remaining risks.

Completion Criteria:
Recovery is verified or explicitly escalated.

## WF-017: Report Generation

Trigger:
An audit, investigation or remediation workflow
reaches a reportable state.

Inputs:
Execution records, findings, evidence and outcomes.

Related Skills:
SK-025, SK-014.

Execution Flow:

1. Retrieve authorized execution records.
2. Summarize website and audit scope.
3. Summarize completed operations.
4. Summarize technical findings.
5. Present affected URLs.
6. Present evidence references.
7. Explain root cause assessments.
8. Present issue priorities.
9. Present recommended solutions.
10. Present approval outcomes.
11. Present executed modifications.
12. Present verification comparisons.
13. Present recovery outcomes when applicable.
14. Present unresolved issues.
15. Present skipped and unavailable checks.
16. Redact sensitive information.
17. Generate supported report format.

Output:
Executive summary, technical report,
remediation summary and evidence references.

Completion Criteria:
Report accurately represents the execution
and its limitations.

## WF-018: Continuous Monitoring

Trigger:
An authorized monitoring schedule becomes due.

Inputs:
Website ID, schedule and monitoring configuration.

Related Skills:
SK-026, SK-027, SK-030, SK-031.

Execution Flow:

1. Validate active monitoring schedule.
2. Validate current website authorization.
3. Validate monitoring permissions.
4. Retrieve previous verified baseline.
5. Execute bounded read-only checks.
6. Collect current technical evidence.
7. Compare current and historical findings.
8. Identify new issues.
9. Identify recurring issues.
10. Identify potentially resolved issues.
11. Validate significant changes.
12. Apply notification rules.
13. Prevent duplicate notifications.
14. Store monitoring results.
15. Prepare recommendations where necessary.

Decision Points:

- No significant change: record monitoring result.
- New issue: create finding and applicable alert.
- Recurring issue: link previous finding history.
- Authorization revoked: stop monitoring.
- Modification required: create recommendation,
  not automatic modification authorization.

Output:
Monitoring history, change records and alerts.

Completion Criteria:
Scheduled monitoring execution has a recorded result.

## WF-019: Failure Handling

Trigger:
A skill, tool or workflow operation fails.

Inputs:
Error information, execution state and retry history.

Related Skills:
SK-029, SK-031, SK-032.

Execution Flow:

1. Capture error information.
2. Classify failure category.
3. Identify affected operations.
4. Determine retry eligibility.
5. Validate remaining execution budget.
6. Apply bounded retry when permitted.
7. Select supported fallback when appropriate.
8. Preserve completed results.
9. Identify dependent operations.
10. Stop unsafe dependent operations.
11. Reconcile uncertain modification state.
12. Continue independent permitted operations.
13. Escalate unresolved critical failures.
14. Record final failure outcome.

Decision Points:

- Temporary failure: bounded retry.
- Permanent failure: no repeated retry.
- Authorization failure: block affected operation.
- Supported fallback: evaluate and execute safely.
- Uncertain modification: reconcile before retry.
- Critical failure: terminate affected workflow.

Output:
Recovery decision, partial results
and final error classification.

Completion Criteria:
Failure is resolved, safely contained or escalated.

## WF-020: Memory and Historical Learning

Trigger:
An execution produces relevant verified results
or reviewed feedback.

Inputs:
Findings, decisions, verification outcomes
and authorized historical context.

Related Skills:
SK-027, SK-028.

Execution Flow:

1. Validate project data scope.
2. Identify relevant execution information.
3. Remove unnecessary sensitive information.
4. Store verified findings.
5. Store supported root cause assessments.
6. Store verified remediation outcomes.
7. Store unsuccessful solution outcomes.
8. Identify recurring patterns.
9. Prepare reusable historical insights.
10. Record reviewed feedback.
11. Apply data retention policies.
12. Retrieve relevant context for future executions.

Decision Points:

- Unverified result: do not store as confirmed fact.
- Historical evidence outdated: require revalidation.
- Proposed policy change: require human review.
- Cross-project information: deny unauthorized access.

Output:
Authorized project history and reviewed insights.

Completion Criteria:
Relevant information is stored with appropriate
evidence, scope and retention controls.

The agent shall not automatically modify its own
security policies, prompts or model weights.

## WF-021: Master Agent Workflow

Trigger:
User submits a goal or an authorized schedule
initiates a workflow.

Inputs:
Goal, website context, user or service identity,
execution mode and budgets.

Related Skills:
All applicable registered skills.

Execution Flow:

Stage 1: Initialization

1. Validate user or service identity.
2. Validate project and website scope.
3. Create execution record.
4. Initialize execution budgets.
5. Retrieve authorized context.

Stage 2: Understanding and Planning

6. Execute WF-002 Goal Understanding.
7. Execute WF-003 Intelligent Execution Planning.
8. Validate the resulting plan.

Stage 3: Technical Investigation

9. Execute WF-004 Website Discovery when required.
10. Execute WF-005 Website Crawling when required.
11. Execute WF-006 Technical SEO Audit.
12. Execute WF-007 Performance Investigation
    when relevant to the goal.
13. Execute WF-008 Root Cause Investigation
    for findings requiring additional evidence.

Stage 4: Decision and Recommendation

14. Execute WF-009 Issue Prioritization.
15. Execute WF-010 Solution Preparation.

Stage 5: Execution Mode Decision

16. Evaluate whether modifications are requested,
    supported and permitted.

Read-only branch:

17. Skip modification workflows.
18. Generate recommendations.
19. Continue to reporting.

Modification branch:

20. Execute WF-011 Approval Management.
21. Wait for valid authorization and approval.
22. Execute WF-012 Backup and Staging Validation.
23. Execute WF-013 Controlled Remediation.
24. Execute WF-014 Result Verification.
25. Execute WF-015 Regression Testing.

Stage 6: Outcome Evaluation

26. Evaluate technical acceptance criteria.
27. Evaluate regression results.
28. Accept verified modifications when all
    applicable acceptance criteria pass.
29. Investigate unresolved outcomes within limits.
30. Execute WF-016 Rollback and Recovery when
    required and authorized.
31. Escalate unresolved safety failures.

Stage 7: Completion

32. Execute WF-017 Report Generation.
33. Execute WF-020 Memory and Historical Learning.
34. Record final execution status.
35. Schedule WF-018 only when explicitly enabled.

Cross-Cutting Workflow:

WF-019 Failure Handling shall be available
throughout the master workflow.

The master workflow shall select only operations
required by the current goal.

It shall not execute every workflow for every request.

## 5. Workflow Execution States

Execution states:

- CREATED
- VALIDATING
- PLANNING
- RUNNING
- INVESTIGATING
- AWAITING_USER_INPUT
- AWAITING_APPROVAL
- PREPARING_MODIFICATION
- MODIFYING
- VERIFYING
- RECOVERING
- REPORTING
- COMPLETED
- PARTIALLY_COMPLETED
- BLOCKED
- FAILED
- CANCELLED
- ESCALATED

Waiting states shall be persisted and shall not
consume active execution resources indefinitely.

Terminal states shall include explicit outcomes,
timestamps and report references when available.

## 6. Workflow State Management

Every execution record shall contain:

- Execution ID
- Workflow ID and version
- Project ID
- Website ID
- Initiating identity
- Structured goal
- Execution mode
- Current state
- Current operation
- Completed operations
- Pending operations
- Failed operations
- Evidence references
- Decision references
- Approval references
- Backup references
- Retry counters
- Replanning counters
- Resource usage
- Cancellation status
- Start timestamp
- Last updated timestamp
- Completion timestamp
- Final outcome

State transitions shall be validated.

Execution state shall be persisted before
entering important waiting states.

Modification state shall be reconciled after
unexpected interruptions.

## 7. Workflow Replanning Rules

The agent may revise its execution plan when:

- New technical evidence becomes available.
- A required tool is unavailable.
- A hypothesis is contradicted.
- A supported alternative is identified.
- An operation fails.
- A dependency changes.
- The current plan cannot achieve the goal.

Replanning shall:

- Remain within authorized website scope.
- Remain within configured execution budgets.
- Preserve completed valid results.
- Respect mandatory safety policies.
- Invalidate approvals when the approved
  modification scope changes.

## 8. Proposed Implementation Phases

Phase 1: Read-Only Audit Foundation

- Website registration.
- Website discovery.
- Website crawling.
- Technical SEO audit.
- Evidence collection.
- Basic reporting.
- Basic orchestration and failure handling.
- Permission and budget enforcement.

Phase 2: Intelligent Investigation

- Goal understanding.
- Intelligent execution planning.
- Performance investigation.
- Root cause investigation.
- Issue prioritization.
- Solution preparation.
- Bounded replanning.

Phase 3: Controlled Remediation

- Approval management.
- Backup and staging validation.
- Supported remediation adapters.
- Result verification.
- Regression testing.
- Rollback and recovery.

Phase 4: Continuous Operations

- Continuous monitoring.
- Historical context retrieval.
- Reviewed learning.
- Advanced reporting.
- Operational optimization.

Each phase shall have its own acceptance criteria,
automated tests and release readiness checks.

## 9. Required Workflow Test Scenarios

- Successful read-only website audit.
- Website authorization failure.
- Invalid website URL.
- Missing sitemap.
- Robots-restricted page.
- Crawl timeout.
- Crawl budget exhaustion.
- Partial technical audit.
- Performance measurement unavailable.
- Conflicting technical evidence.
- Root cause investigation failure.
- Unsupported remediation.
- Approval waiting and resumption.
- Approval rejection.
- Approval expiration.
- Changed remediation plan.
- Missing required backup.
- Failed staging verification.
- Production modification disabled.
- Successful supported modification.
- Interrupted modification execution.
- Successful post-change verification.
- Functional regression.
- Visual regression.
- Successful authorized rollback.
- Failed rollback.
- User cancellation.
- Monitoring authorization revoked.
- Duplicate monitoring alert prevention.
- Historical context retrieval.
- Cross-project access prevention.

## 10. Approval Status

Draft - Pending stakeholder review.

The workflows define planned behavior.
Actual orchestration, persistence, tool contracts,
integrations and safety controls shall be implemented
and validated incrementally.

