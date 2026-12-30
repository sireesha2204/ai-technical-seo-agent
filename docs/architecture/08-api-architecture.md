# API Architecture Specification

## 1. Document Information

Project: AI-Powered Autonomous Technical SEO Engineer
Document ID: SEO-ARCH-008
Version: 0.1.0
Status: Draft

Framework: FastAPI
API Style: REST
Data Format: JSON
Schema Validation: Pydantic
API Documentation: OpenAPI

## 2. Purpose

Define the communication architecture between
the frontend, application services, AI agent,
workflow engine, database and external integrations.

The API shall support secure, validated,
controlled and auditable application operations.

## 3. Architecture Principles

- Resource-oriented REST APIs.
- Versioned API contracts.
- Typed request and response schemas.
- Explicit authentication.
- Deterministic authorization.
- Project-level data isolation.
- Website-level scope enforcement.
- Asynchronous long-running execution.
- Consistent error handling.
- Idempotent action submission.
- Controlled resource consumption.
- Evidence-based agent responses.
- Approval-controlled modifications.
- Backward-compatible API evolution.

## 4. API Base URL

Development:

http://127.0.0.1:8000/api/v1

Production:

HTTPS-enabled authorized application domain.

API prefix:

/api/v1

## 5. Communication Architecture

User
    -> React Frontend
    -> FastAPI Router
    -> Authentication
    -> Request Validation
    -> Authorization
    -> Application Service
    -> Agent Orchestrator
    -> Workflow Engine
    -> Security Policy Engine
    -> Registered Skills and Tools
    -> Authorized Website or Integration
    -> Evidence Collection
    -> PostgreSQL
    -> Response Validation
    -> Frontend

The frontend shall not directly access
the database.

The AI model shall not directly execute
unrestricted tools or website modifications.

## 6. API Versioning

Initial version: v1.

Breaking changes shall require an
appropriate versioning strategy.

Compatible changes may include:

- Additional optional response fields.
- New supported endpoints.
- Additional compatible capabilities.

## 7. HTTP Method Standards

GET:
Retrieve authorized resources.

POST:
Create resources or submit explicit actions.

PATCH:
Update supported resource fields.

DELETE:
Remove or revoke supported associations.

GET requests shall not intentionally
perform external website modifications.

## 8. System and Health APIs

GET /health/live
GET /health/ready
GET /system/capabilities

Responsibilities:

- Verify application availability.
- Verify mandatory dependency readiness.
- Return supported application capabilities.
- Identify enabled and disabled features.

Health responses shall not expose
credentials or sensitive infrastructure details.

## 9. Authentication APIs

POST /auth/login
POST /auth/logout
POST /auth/refresh
GET /auth/me

Responsibilities:

- Authenticate users.
- Establish secure sessions.
- Refresh valid sessions.
- Revoke sessions.
- Retrieve authenticated user information.

Authentication mechanisms shall be
finalized in security architecture.

## 10. User and Permission APIs

GET /users
POST /users
GET /users/{id}
PATCH /users/{id}
GET /roles
GET /permissions

Supported roles:

- SYSTEM_ADMIN
- SEO_ENGINEER
- WEBSITE_ADMIN
- MANAGER
- VIEWER

Required controls:

- Administrative authorization.
- Input validation.
- Role assignment restrictions.
- Account status validation.
- Privilege escalation prevention.
- Audit event generation.

## 11. Project Management APIs

POST /projects
GET /projects
GET /projects/{id}
PATCH /projects/{id}
GET /projects/{id}/members
POST /projects/{id}/members
DELETE /projects/{id}/members/{member_id}

Responsibilities:

- Create authorized projects.
- Retrieve project information.
- Update supported project settings.
- Assign permitted project memberships.
- Revoke project access.

Every operation shall validate
current project authorization.

## 12. Website Management APIs

POST /websites
GET /websites
GET /websites/{id}
PATCH /websites/{id}

POST /websites/{id}/authorizations

POST /websites/{id}/authorizations/{auth_id}/verify

POST /websites/{id}/authorizations/{auth_id}/revoke

Responsibilities:

- Register websites.
- Validate website URLs.
- Validate network destination safety.
- Manage website configurations.
- Verify authorized website scope.
- Revoke website authorization.

Website registration shall not automatically
establish ownership or modification permission.

## 13. AI Agent Execution APIs

POST /executions
GET /executions
GET /executions/{id}
GET /executions/{id}/plan
GET /executions/{id}/progress
GET /executions/{id}/events
POST /executions/{id}/input
POST /executions/{id}/cancel
POST /executions/{id}/retry

Responsibilities:

- Accept natural language user goals.
- Create structured execution records.
- Schedule eligible processing.
- Retrieve agent execution state.
- Retrieve current execution plan.
- Retrieve live progress.
- Accept required user information.
- Request safe cancellation.
- Create linked retry executions.

Terminal executions shall not be
directly resumed by the retry endpoint.

## 14. Execution Creation Contract

Endpoint:

POST /api/v1/executions

Example request:

{
    "website_id": "550e8400-e29b-41d4-a716-446655440000",
    "goal": "Improve website performance to 90+",
    "execution_mode": "READ_ONLY",
    "constraints": {
        "preserve_design": true,
        "preserve_functionality": true,
        "allow_production_changes": false
    },
    "target_performance_score": 90
}

Validation requirements:

- Valid website identifier.
- Supported user goal.
- Authorized website access.
- Supported execution mode.
- Valid resource limits.
- Valid user constraints.

Trusted identity and effective permissions
shall be determined by the server.

Example response:

{
    "success": true,
    "data": {
        "execution_id": "660e8400-e29b-41d4-a716-446655440000",
        "state": "CREATED",
        "execution_mode": "READ_ONLY",
        "message": "Execution accepted for processing"
    }
}

HTTP Status:

202 Accepted.

Acceptance does not indicate that
the execution has completed successfully.

## 15. Execution Progress Contract

Endpoint:

GET /executions/{id}/progress

Proposed response fields:

- execution_id
- current_state
- current_activity
- completed_operations
- known_total_operations
- discovered_pages
- processed_pages
- failed_pages
- confirmed_findings
- pending_operations
- progress_percentage
- progress_is_estimated
- updated_at

Progress percentage may be null when
total required work is unknown.

Dynamic replanning may change
the estimated remaining work.

The frontend shall not fabricate progress.

## 16. Live Execution Events

Initial implementation:

Periodic HTTP polling.

Advanced implementation candidate:

Server-Sent Events (SSE).

Endpoint:

GET /executions/{id}/events

Supported event types:

- execution.state_changed
- execution.progress_updated
- plan.created
- operation.started
- operation.completed
- finding.confirmed
- user_input.required
- approval.required
- verification.completed
- recovery.required
- execution.finalized

Event payload:

- event_id
- execution_id
- sequence
- event_type
- timestamp
- sanitized_data

SSE shall support authorized reconnection
and event replay where available.

Access revocation shall terminate
unauthorized event connections.

Polling shall remain a supported fallback.

## 17. Crawling and Technical SEO APIs

GET /executions/{id}/crawl-runs
GET /crawl-runs/{id}/pages
GET /crawl-pages/{id}
GET /crawl-pages/{id}/links
GET /executions/{id}/performance

Supported observations:

- Discovered URLs.
- HTTP status codes.
- Redirect information.
- Robots directives.
- Sitemap observations.
- Canonical URLs.
- Indexability signals.
- Internal and external links.
- Page titles.
- Meta descriptions.
- Heading structure.
- Image attributes.
- Structured data.
- HTTPS observations.
- Performance measurements.

Unavailable observations shall remain
explicitly unavailable.

Indexability signals shall not be
represented as confirmed Google indexing.

Laboratory and field performance metrics
shall be identified separately.

## 18. Findings and Evidence APIs

GET /findings
GET /findings/{id}
GET /findings/{id}/evidence
GET /findings/{id}/hypotheses
GET /evidence/{id}
GET /evidence/{id}/content

Finding response fields:

- finding_id
- website_id
- execution_id
- issue_code
- category
- title
- description
- affected_resource
- priority
- confidence
- status
- evidence_references
- detected_at

Priority levels:

P0: Critical.
P1: High.
P2: Medium.
P3: Low.
P4: Informational.

Evidence response fields:

- evidence_id
- evidence_type
- source_resource
- collection_method
- tool_version
- collected_at
- sensitivity_classification

Evidence retrieval shall validate
current project and website permissions.

Raw storage paths shall not be exposed.

## 19. Remediation Plan APIs

GET /remediation-plans
GET /remediation-plans/{id}

POST /remediation-plans/{id}/approval-requests

Responsibilities:

- Retrieve proposed solutions.
- Retrieve exact remediation steps.
- Present expected benefits.
- Present identified risks.
- Present backup requirements.
- Present verification requirements.
- Present recovery requirements.
- Request applicable human approval.

Approved plan versions shall be immutable.

Changed plan content shall require
renewed approval where applicable.

## 20. Approval Management APIs

GET /approvals
GET /approvals/{id}
POST /approvals/{id}/approve
POST /approvals/{id}/reject
POST /approvals/{id}/revoke

Proposed approval request fields:

- expected_plan_version
- expected_plan_hash
- expected_approval_version
- decision_reason

Approval validation shall include:

- Authenticated approver identity.
- Current approver permission.
- Exact plan version.
- Exact plan integrity hash.
- Authorized website.
- Target environment.
- Approval expiration.
- Independent review requirements.
- Current security policies.

The agent shall not approve
its own modification proposals.

Approval shall not bypass backup,
staging or verification requirements.

Approval acceptance shall not imply
successful website modification.

## 21. Modification and Recovery APIs

GET /modifications/{id}
GET /modifications/{id}/verification
GET /modifications/{id}/regressions
GET /modifications/{id}/backups

POST /modifications/{id}/recovery-requests

GET /recoveries/{id}

Modification execution shall be coordinated
by the trusted workflow engine.

No public generic execute-tool endpoint
shall permit arbitrary external operations.

Recovery validation shall include:

- Current recovery authorization.
- Supported recovery procedure.
- Backup integrity.
- Expected resource state.
- Concurrent modification conflicts.
- Recovery safety conditions.

Recovery request acceptance shall not
imply successful restoration.

Modification and recovery capabilities
shall remain disabled until implemented
and validated.

Production modifications shall remain
disabled during initial development.

## 22. Reporting APIs

GET /reports
GET /reports/{id}
GET /reports/{id}/download
POST /executions/{id}/reports

Supported report formats:

- Structured JSON.
- HTML.
- PDF when implemented.

Report content:

- Website information.
- Execution scope.
- Technical findings.
- Evidence references.
- Issue priorities.
- Supported root causes.
- Proposed recommendations.
- Approval outcomes.
- Modification outcomes.
- Verification results.
- Recovery outcomes.
- Unresolved conditions.
- Skipped checks.

Report downloads shall validate
current project and website access.

## 23. Continuous Monitoring APIs

POST /monitoring/schedules
GET /monitoring/schedules
PATCH /monitoring/schedules/{id}

POST /monitoring/schedules/{id}/pause

POST /monitoring/schedules/{id}/resume

GET /monitoring/schedules/{id}/runs

Schedule request fields:

- website_id
- schedule_expression
- timezone
- monitoring_checks
- notification_preferences
- delegated_scope

Monitoring shall be explicitly enabled.

Scheduled execution shall revalidate
current authorization before processing.

Monitoring shall not automatically
authorize website modifications.

## 24. Agent Memory and Governance APIs

GET /websites/{id}/history
GET /executions/{id}/decisions
GET /executions/{id}/usage
GET /audit-events
GET /notifications
POST /notifications/{id}/read

Responsibilities:

- Retrieve verified historical outcomes.
- Retrieve concise agent decision summaries.
- Retrieve AI and tool resource usage.
- Retrieve authorized audit records.
- Retrieve operational notifications.

Private model reasoning shall not be
exposed through API responses.

Historical memory shall remain
project-scoped and website-scoped.

## 25. Request Validation

Use Pydantic schemas.

Validation requirements:

- Required fields.
- Supported data types.
- Maximum string lengths.
- Supported enumeration values.
- Numeric ranges.
- UUID validation.
- URL syntax validation.
- Allowed operation values.
- Maximum request body size.

Unexpected fields shall be rejected
where strict contracts are required.

Schema validation shall not replace
authorization or business validation.

## 26. Standard Success Response

{
    "success": true,
    "data": {},
    "meta": {
        "request_id": "request-reference",
        "api_version": "v1"
    }
}

Endpoint-specific typed data schemas
shall be used.

File downloads, SSE responses and
HTTP 204 responses shall use their
appropriate protocol-specific formats.

## 27. Standard Error Response

Use a Problem Details-compatible
error format based on RFC 9457.

Example:

{
    "type": "about:blank",
    "title": "Forbidden",
    "status": 403,
    "detail": "The requested operation is not permitted.",
    "code": "WEBSITE_SCOPE_DENIED",
    "request_id": "request-reference"
}

Errors shall not expose:

- Stack traces.
- Database credentials.
- API keys.
- Internal filesystem paths.
- Sensitive provider responses.
- Unauthorized resource information.

## 28. HTTP Status Codes

200: Successful retrieval or action.
201: Resource created.
202: Asynchronous processing accepted.
204: Successful action without response body.
400: Invalid request semantics.
401: Authentication required or invalid.
403: Operation forbidden.
404: Resource unavailable.
409: State or request conflict.
413: Request content too large.
422: Request validation failure.
429: Request or resource limit exceeded.
500: Unexpected application failure.
503: Required service unavailable.

## 29. Application Error Codes

AUTHENTICATION_REQUIRED
INVALID_SESSION
PERMISSION_DENIED
PROJECT_ACCESS_DENIED
WEBSITE_SCOPE_DENIED
WEBSITE_AUTHORIZATION_REQUIRED
WEBSITE_AUTHORIZATION_REVOKED
INVALID_TARGET_URL
PROHIBITED_NETWORK_DESTINATION
INVALID_EXECUTION_MODE
INVALID_EXECUTION_STATE
INVALID_STATE_TRANSITION
EXECUTION_NOT_FOUND
EXECUTION_BUDGET_EXHAUSTED
EXECUTION_CONFLICT
TOOL_UNAVAILABLE
TOOL_NOT_PERMITTED
APPROVAL_REQUIRED
APPROVAL_EXPIRED
APPROVAL_REVOKED
APPROVAL_PLAN_MISMATCH
BACKUP_REQUIRED
MODIFICATION_DISABLED
RECOVERY_NOT_AUTHORIZED
EVIDENCE_NOT_AVAILABLE
RATE_LIMIT_EXCEEDED
DEPENDENCY_UNAVAILABLE
INTERNAL_ERROR

Error codes shall remain stable
within compatible API versions.

## 30. Pagination and Filtering

List endpoints shall support
bounded pagination.

Proposed parameters:

- limit
- cursor
- sort
- order

Default limit: 25 records.
Maximum limit: 100 records.

Finding filters:

- website_id
- execution_id
- category
- priority
- confidence
- status

Execution filters:

- website_id
- state
- execution_mode
- created_from
- created_to

Cursor values shall be validated
against applicable query context.

Sorting fields shall use an
explicit allowlist.

## 31. Idempotency

Applicable action endpoints shall
support an Idempotency-Key header.

Examples:

- Create execution.
- Generate report.
- Submit approval decision.
- Request recovery.

Idempotency records shall be scoped
to the authenticated actor and operation.

Matching repeated requests shall
return the recorded result where applicable.

Incompatible reuse of an existing
idempotency key shall return a conflict.

## 32. Concurrency Management

Mutable resources shall support
appropriate version validation.

Examples:

- Website configuration.
- Execution state.
- Approval request.
- Monitoring schedule.

Optimistic concurrency controls shall
prevent conflicting updates.

Expected resource versions or HTTP
conditional requests may be used.

Concurrent approval requests shall not
cause duplicate external modifications.

## 33. Asynchronous Execution

Long-running operations shall not
block ordinary API request handling.

Execution flow:

1. Validate incoming request.
2. Validate authorization.
3. Create execution record.
4. Persist durable dispatch event.
5. Return HTTP 202 Accepted.
6. Worker claims eligible execution.
7. Agent performs authorized operations.
8. Persist progress and evidence.
9. Publish execution events.
10. Generate final report.

FastAPI background tasks alone shall
not be treated as a durable execution queue.

The durable processing mechanism shall
be finalized before enabling long-running
website audits.

## 34. API Security

Required controls:

- Authentication.
- Role-based authorization.
- Project-level authorization.
- Website-level scope validation.
- Object-level access checks.
- Input validation.
- Output filtering.
- Rate limiting.
- Request size limits.
- Secure transport.
- Restricted CORS.
- CSRF protection where applicable.
- Session expiration.
- Secret redaction.
- Audit logging.

The API shall prevent:

- Broken object-level authorization.
- Privilege escalation.
- Mass assignment.
- Unauthorized data exposure.
- Server-side request forgery.
- Unrestricted resource consumption.
- Approval bypass.
- Unauthorized modification.
- Cross-project data leakage.

## 35. Rate Limiting

Separate limits shall be considered for:

- Authentication requests.
- General API requests.
- Execution creation.
- Concurrent executions.
- Evidence downloads.
- AI provider usage.
- External website requests.

Limits shall consider:

- Authenticated identity.
- Project.
- Website.
- Operation category.
- Available resource budget.

Exact limits require security and
performance review.

## 36. CORS and Transport

Development frontend origin candidate:

http://localhost:5173

Development backend origin:

http://127.0.0.1:8000

Only required origins shall be allowed.

Credentialed requests shall not use
unrestricted wildcard origins.

Production APIs shall use HTTPS.

Cookie, CSRF and cross-origin policies
shall be reviewed together.

## 37. External Integration Architecture

External integrations may include:

- Authorized website HTTP access.
- HTTPX.
- Playwright.
- Lighthouse.
- AI provider APIs.
- Google Search Console.
- PageSpeed Insights.
- Chrome UX Report.
- Supported WordPress and CMS adapters.

External integrations shall be accessed
through registered controlled adapters.

Frontend clients shall not receive
backend integration credentials.

The agent shall not construct
unrestricted integration requests.

## 38. OpenAPI Documentation

FastAPI shall generate an OpenAPI schema.

Development documentation endpoints:

/docs
/redoc
/openapi.json

Documentation shall include:

- Endpoint descriptions.
- Request schemas.
- Response schemas.
- Error responses.
- Authentication requirements.
- Example payloads.

Production documentation exposure
shall be controlled by deployment policy.

## 39. API Observability

Each request shall have a request identifier.

Applicable requests shall also reference:

- Correlation identifier.
- Execution identifier.
- Project identifier.
- Authenticated actor reference.
- Endpoint.
- Response status.
- Duration.
- Authorization outcome.

Logs shall use structured formats.

Sensitive request and response content
shall not be logged by default.

## 40. Proposed Folder Structure

backend/app/
    main.py
    api/
        dependencies.py
        error_handlers.py
        middleware.py
        v1/
            router.py
            health.py
            auth.py
            users.py
            projects.py
            websites.py
            executions.py
            crawling.py
            findings.py
            evidence.py
            remediation.py
            approvals.py
            modifications.py
            recovery.py
            reports.py
            monitoring.py
            governance.py
            notifications.py

backend/app/schemas/
    common.py
    auth.py
    user.py
    project.py
    website.py
    execution.py
    finding.py
    evidence.py
    approval.py
    remediation.py
    report.py
    monitoring.py
    errors.py

backend/tests/contract/
    test_api_schemas.py
    test_openapi_contract.py

backend/tests/integration/
    test_website_api.py
    test_execution_api.py
    test_findings_api.py
    test_approval_api.py

backend/tests/security/
    test_api_authorization.py
    test_project_isolation.py
    test_api_rate_limits.py

Files shall be created incrementally
during application implementation.

## 41. API Implementation Phases

Phase 1: Read-Only Foundation

- Health endpoints.
- Authentication.
- Project management.
- Website management.
- Basic execution APIs.
- Crawl observation APIs.
- Finding and evidence APIs.
- Basic reporting.
- Mandatory audit controls.

Phase 2: Agent Intelligence

- Advanced execution planning.
- Diagnostic hypothesis retrieval.
- Performance measurements.
- Agent decision summaries.
- Resource usage.
- Advanced progress reporting.

Phase 3: Controlled Remediation

- Remediation plans.
- Approval management.
- Modification status.
- Verification results.
- Regression results.
- Recovery requests.

Phase 4: Continuous Operations

- Monitoring schedules.
- Historical outcomes.
- Notifications.
- Advanced operational reporting.

Mandatory security controls shall
be implemented before related
endpoints are exposed.

## 42. API Testing Requirements

API-001: Validate health endpoint.
API-002: Validate readiness endpoint.
API-003: Reject unauthenticated request.
API-004: Reject unauthorized role.
API-005: Reject cross-project access.
API-006: Register valid website.
API-007: Reject prohibited target URL.
API-008: Reject unauthorized website execution.
API-009: Accept valid execution request.
API-010: Return HTTP 202 for asynchronous work.
API-011: Prevent duplicate execution creation.
API-012: Reject incompatible idempotency reuse.
API-013: Retrieve actual execution state.
API-014: Retrieve bounded progress information.
API-015: Validate user input resumption.
API-016: Request safe cancellation.
API-017: Retrieve paginated findings.
API-018: Validate evidence authorization.
API-019: Prevent cross-project evidence access.
API-020: Reject invalid approval decision.
API-021: Reject expired approval.
API-022: Reject changed approved plan.
API-023: Block modification in read-only mode.
API-024: Reject unsupported recovery request.
API-025: Validate report download authorization.
API-026: Validate monitoring configuration.
API-027: Reject excessive request size.
API-028: Enforce configured rate limits.
API-029: Prevent mass assignment.
API-030: Prevent sensitive error disclosure.
API-031: Validate OpenAPI contract.
API-032: Validate event reconnection.
API-033: Handle concurrent resource updates.
API-034: Enforce authorization revocation.
API-035: Validate structured audit events.

## 43. Pending Architecture Decisions

- Authentication and session mechanism.
- Exact API rate limits.
- Durable worker dispatch mechanism.
- SSE implementation and event retention.
- Idempotency persistence and retention.
- Conditional request strategy.
- Production API documentation access.
- Report storage and download mechanism.
- API gateway requirements.
- Global administrative role assignments.

These decisions shall be finalized before
enabling dependent capabilities.

## 44. Approval Status

Draft - Pending architecture review.

This document defines proposed API contracts.

Creating this document does not establish
that FastAPI endpoints, authentication,
background processing, monitoring or
website modification capabilities exist.

Implementation status shall be established
using working code and automated tests.

