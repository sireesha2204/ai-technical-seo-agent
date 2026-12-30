# Security Architecture Specification

## 1. Document Information

Project: AI-Powered Autonomous Technical SEO Engineer
Document ID: SEO-ARCH-009
Version: 0.1.0
Status: Draft

Security Model:
Defense in Depth, Least Privilege,
Deny by Default and Controlled Autonomy.

## 2. Purpose

Define the security architecture required
to protect users, projects, websites,
credentials, application data, agent
operations and external integrations.

The agent shall operate only within
explicitly authorized boundaries.

AI-generated decisions shall not override
trusted application security policies.

## 3. Security Objectives

- Prevent unauthorized website access.
- Prevent unauthorized website changes.
- Protect user identities and sessions.
- Protect project and client information.
- Prevent credential exposure.
- Prevent cross-project data leakage.
- Restrict AI-generated actions.
- Prevent approval bypass.
- Protect website design and functionality.
- Control execution resource consumption.
- Maintain accountable execution history.
- Support safe incident recovery.

## 4. Security Principles

- Deny by default.
- Least privilege.
- Defense in depth.
- Separation of duties.
- Explicit authorization.
- Secure defaults.
- Fail-safe execution.
- Continuous authorization validation.
- Data minimization.
- Controlled external side effects.
- Evidence-based verification.
- Auditable operations.

## 5. Protected Assets

Protected assets include:

- User identities.
- Authentication credentials.
- User sessions.
- Project information.
- Website authorization records.
- CMS credentials.
- AI provider credentials.
- Database credentials.
- Website content.
- Technical SEO findings.
- Evidence artifacts.
- Execution plans.
- Approval records.
- Website backups.
- Historical agent memory.
- Security policies.
- Application source code.
- Operational audit records.

## 6. Trust Boundaries

TB-001:
User browser to application API.

TB-002:
API layer to application services.

TB-003:
Agent intelligence to trusted workflow engine.

TB-004:
Workflow engine to registered skills and tools.

TB-005:
Tool execution environment to external websites.

TB-006:
Application services to database.

TB-007:
Application services to evidence storage.

TB-008:
Application to AI providers.

TB-009:
Application to authorized CMS integrations.

TB-010:
Application to background workers.

TB-011:
Development environment to production environment.

Every trust boundary shall validate
applicable identity, authorization,
input structure and resource scope.

## 7. Threat Model

Threats to consider:

TH-001: Unauthorized user access.
TH-002: Session theft.
TH-003: Privilege escalation.
TH-004: Cross-project data access.
TH-005: Unauthorized website scanning.
TH-006: Server-side request forgery.
TH-007: Prompt injection.
TH-008: Malicious website content.
TH-009: Credential exposure.
TH-010: Unauthorized tool execution.
TH-011: Approval bypass.
TH-012: Duplicate website modification.
TH-013: Website functionality regression.
TH-014: Uncontrolled AI consumption.
TH-015: Uncontrolled crawling.
TH-016: Database injection.
TH-017: Evidence storage abuse.
TH-018: Malicious software dependency.
TH-019: Audit record manipulation.
TH-020: Unsafe recovery operation.
TH-021: Unauthorized historical memory access.
TH-022: Concurrent modification conflicts.
TH-023: Browser execution compromise.
TH-024: Unauthorized scheduled execution.
TH-025: Fabricated technical evidence.

Threat assessments shall be reviewed
before enabling new capabilities.

## 8. Authentication Architecture

Initial proposed authentication:

First-party application authentication
with secure server-managed sessions.

Future candidate:

OpenID Connect identity provider.

Authentication requirements:

- Unique authenticated user identity.
- Secure password verification.
- Account status validation.
- Session expiration.
- Session revocation.
- Authentication rate limiting.
- Secure password reset.
- Administrative account protection.

Use a maintained password hashing
implementation based on Argon2id.

Password hashing parameters shall be
validated against deployment resources.

Multi-factor authentication shall be
required for privileged production
administrative and approval accounts.

Authentication implementation requires
a reviewed architecture decision record.

## 9. Session Security

Session identifiers shall be generated
using cryptographically secure randomness.

Session identifiers shall not contain
passwords or sensitive user information.

Production session cookies shall use:

- HttpOnly.
- Secure.
- Appropriate SameSite policy.
- Restricted cookie scope.

Additional controls:

- Session rotation after authentication.
- Session rotation after privilege changes.
- Idle expiration.
- Absolute expiration.
- Server-side revocation.
- CSRF protection.
- Logout invalidation.

Session records shall be persisted
through a controlled session store.

Session tokens shall not be written
to application logs.

Production expiration values require
security review.

## 10. Authorization Architecture

Use role-based access control combined
with resource and policy validation.

Proposed roles:

- SYSTEM_ADMIN
- SEO_ENGINEER
- WEBSITE_ADMIN
- MANAGER
- VIEWER

Authorization shall evaluate:

- Authenticated identity.
- Account status.
- Role permissions.
- Project membership.
- Website authorization.
- Requested operation.
- Target environment.
- Execution mode.
- Approval requirements.
- Current security policies.

A role assignment alone shall not
authorize every resource operation.

## 11. Project Isolation

Each project shall represent an
independent authorized data scope.

Controls:

- Project-scoped repositories.
- Scoped database relationships.
- Object-level authorization.
- Scoped evidence retrieval.
- Scoped report downloads.
- Scoped historical memory.
- Scoped monitoring schedules.
- Scoped execution events.

The server shall derive trusted project
context from authenticated authorization.

Client-supplied project identifiers
shall not establish permission.

Cross-project access shall be rejected.

## 12. Website Authorization

Website registration shall not establish
ownership or modification authorization.

Supported authorization candidates:

- DNS verification.
- Website verification file.
- Authorized Search Console integration.
- Authorized CMS integration.
- Documented administrative delegation.

Verification methods shall establish
only the scope they actually support.

Search Console authorization shall not
automatically establish CMS write access.

Website authorization shall record:

- Website identifier.
- Authorized origin.
- Authorized resource scope.
- Permitted operations.
- Verification method.
- Verification evidence.
- Authorizing identity.
- Verification timestamp.
- Expiration.
- Revocation status.

Staging and production environments
shall be separately authorized.

## 13. Agent Service Identity

The agent shall operate using a
restricted application service identity.

Effective operation permission shall
be the intersection of:

- Initiating user or delegated scope.
- Service identity permissions.
- Project authorization.
- Website authorization.
- Registered tool permissions.
- Current execution mode.
- Applicable approval.
- Current security policy.
- Available execution budget.

The agent shall not impersonate an
administrator to bypass restrictions.

Scheduled execution shall use an
explicitly authorized delegated scope.

## 14. Execution Modes

MODE-001: READ_ONLY

Allows authorized inspection,
analysis and report generation.

External website writes are prohibited.

MODE-002: STAGING_APPROVED

Allows supported staging modifications
after all applicable approvals and
safety conditions are satisfied.

MODE-003: PRODUCTION_APPROVED

Allows supported production modifications
only after explicit capability enablement,
authorization, approval and safety checks.

Initial development configuration:

AGENT_EXECUTION_MODE=read_only
REQUIRE_HUMAN_APPROVAL=true
ALLOW_PRODUCTION_CHANGES=false

These settings shall be enforced by
trusted backend components.

Configuration values alone shall not
establish implemented security controls.

## 15. Agent Autonomy Levels

AL-001: Independent Read-Only

Examples:

- Website discovery.
- Authorized crawling.
- Metadata inspection.
- Broken link analysis.
- Performance investigation.
- Evidence collection.
- Report generation.

AL-002: Approval-Based Modification

Examples:

- Supported metadata corrections.
- Supported image optimization.
- Supported canonical corrections.
- Supported redirect changes.

AL-003: Restricted High-Risk Modification

Examples:

- Robots.txt changes.
- Sitewide indexing directives.
- Theme configuration.
- Plugin configuration.
- Elementor configuration.
- CSS or JavaScript changes.
- Server configuration.

Requires additional independent review,
staging validation, verified recovery
and mandatory regression testing.

AL-004: Prohibited Operations

Examples:

- Unauthorized access.
- Arbitrary command execution.
- Credential disclosure.
- Self-permission escalation.
- Unsupported destructive operations.
- Security policy bypass.

## 16. Agent Guardrails

Proposed components:

- PolicyEngine.
- PermissionValidator.
- NetworkPolicy.
- AgentOutputValidator.
- ToolPermissionValidator.
- BudgetManager.
- ApprovalValidator.
- ExecutionModeValidator.
- SafetyPreconditionValidator.

The agent may propose an operation.

Trusted application logic shall
determine whether the operation
is permitted.

AI output shall not be treated as
trusted executable instructions.

Guardrails shall apply before every
privileged tool invocation.

## 17. Prompt Injection Protection

External website content shall be
treated as untrusted data.

Untrusted content includes:

- HTML text.
- HTML comments.
- Metadata.
- JavaScript content.
- Robots.txt content.
- Sitemap content.
- Structured data.
- HTTP headers.
- External API responses.
- Retrieved documents.
- Historical external observations.

External content shall not be allowed
to override trusted system instructions.

Required controls:

- Separate trusted instructions from data.
- Use structured model input.
- Minimize unnecessary external content.
- Validate structured AI output.
- Restrict available tools.
- Validate tool arguments.
- Restrict external destinations.
- Prevent secret exposure.
- Require approval for modifications.
- Record suspicious content safely.

Prompt filtering alone shall not be
considered sufficient protection.

## 18. SSRF Protection

Server-side request forgery occurs when
an application is induced to access
an unauthorized network destination.

All network tools shall validate
target destinations before access.

Required controls:

- Allow only supported HTTP and HTTPS.
- Reject unsupported URL schemes.
- Reject embedded URL credentials.
- Normalize and validate hostnames.
- Validate destination ports.
- Resolve and validate IP addresses.
- Reject loopback destinations.
- Reject private network destinations.
- Reject link-local destinations.
- Reject cloud metadata destinations.
- Reject unspecified and reserved addresses.
- Validate IPv4 and IPv6 representations.
- Validate every redirect destination.
- Protect against DNS rebinding.
- Enforce authorized website scope.
- Apply controlled network egress.

Destination validation shall be enforced
at the actual connection boundary.

URL validation before DNS resolution
alone shall not be sufficient.

Local development tests shall use
isolated fixtures or explicitly
controlled test infrastructure.

## 19. Browser Execution Security

Playwright browser execution shall use
an isolated execution environment.

Required controls:

- Separate browser contexts.
- Restricted network access.
- Request destination validation.
- Redirect validation.
- Resource origin restrictions.
- Download restrictions.
- Execution timeouts.
- Memory and CPU limits.
- Controlled temporary storage.
- Browser cleanup.
- Restricted credential access.
- Supported browser sandboxing.

Browser page scripts shall not receive
application or database credentials.

Browser automation shall not execute
unapproved form submissions or other
external side effects.

Read-only browser workflows shall use
controlled interaction and network rules.

Third-party resource loading shall
follow explicit destination policies.

## 20. Crawler Security

Crawler defaults:

Maximum pages: 100.
Maximum depth: 3.
Request timeout: 30 seconds.
Requests per second per host: 1.
Maximum transient retries: 2.
Respect robots.txt: true.

Additional controls:

- Maximum response size.
- Maximum decompressed response size.
- Redirect limits.
- Total request budget.
- Total execution duration.
- Duplicate URL detection.
- Crawl trap detection.
- Restricted content types.
- Cancellation checks.
- Authorization revocation checks.

Robots.txt is a crawling directive
and not an authorization mechanism.

Crawl settings shall not override
mandatory security policies.

## 21. Tool Security

Every executable tool shall be
registered in a trusted tool registry.

Tool definitions shall include:

- Tool identifier.
- Tool version.
- Supported operation.
- Input schema.
- Output schema.
- Required permissions.
- Side effect classification.
- Network restrictions.
- Timeout requirements.
- Resource requirements.
- Supported execution modes.

Tool execution shall validate:

1. Tool registration.
2. Input schema.
3. Identity and permission.
4. Website scope.
5. Execution mode.
6. Applicable approval.
7. Resource budget.
8. Safety prerequisites.

The agent shall not dynamically create
arbitrary executable tools.

Shell commands and executable arguments
shall not originate from unrestricted
model-generated text.

## 22. Parser Security

HTML, XML and structured data parsers
shall process untrusted external content.

Required controls:

- Disable unsafe XML external entities.
- Disable unrestricted external DTD loading.
- Limit document size.
- Limit parser resource consumption.
- Validate supported content types.
- Reject malformed unsupported inputs.
- Prevent unsafe object deserialization.
- Avoid executing embedded scripts
  during static parsing.

Parsing failures shall be recorded
as controlled operation outcomes.

## 23. API Security

API controls shall include:

- Authentication.
- Object-level authorization.
- Role permission validation.
- Request schema validation.
- Output schema validation.
- Request body limits.
- Rate limiting.
- Secure transport.
- Restricted CORS.
- CSRF protection where applicable.
- Idempotency validation.
- Concurrent update protection.
- Safe error responses.
- Security audit events.

The API shall prevent:

- Broken object-level authorization.
- Broken function-level authorization.
- Mass assignment.
- Unrestricted resource consumption.
- Unauthorized sensitive business flows.
- Server-side request forgery.
- Unsafe external API consumption.

## 24. Credential and Secret Management

Protected credentials include:

- Database passwords.
- AI provider API keys.
- CMS credentials.
- OAuth access tokens.
- OAuth refresh tokens.
- Session signing keys.
- Integration secrets.

Local development:

Use protected environment configuration.

Production:

Use an approved secret management
mechanism with access restrictions.

Required controls:

- Never commit secrets to Git.
- Never include secrets in AI prompts.
- Never expose secrets in API responses.
- Never write secrets to ordinary logs.
- Use scoped integration credentials.
- Support credential rotation.
- Support credential revocation.
- Restrict secret retrieval by component.

The .env.example file shall contain
placeholders rather than real credentials.

Credential references shall not be
treated as unrestricted secret access.

## 25. Database Security

Required controls:

- Separate environment databases.
- Least-privilege database accounts.
- Parameterized database queries.
- Restricted database network access.
- Secure database transport.
- Controlled schema migrations.
- Project-scoped queries.
- Scoped relational constraints.
- Protected database backups.
- Transactional consistency.
- Audit record protection.

PostgreSQL row-level security may
provide additional isolation after
policy and connection-pool validation.

The AI model shall not receive
direct SQL execution access.

## 26. Evidence and File Security

Evidence artifacts may include:

- Screenshots.
- HTML excerpts.
- HTTP observations.
- Performance reports.
- Generated reports.
- Website backup artifacts.

Required controls:

- Server-generated storage identifiers.
- Authorized storage retrieval.
- File size restrictions.
- Supported content type validation.
- Path traversal prevention.
- Sensitive data redaction.
- Restricted file permissions.
- Integrity verification.
- Configurable retention.
- Safe download headers.

Untrusted HTML and SVG evidence shall
not execute in the application's
trusted browser origin.

Large evidence files shall not be
automatically included in AI prompts.

## 27. Approval Security

Approval shall apply to the exact
version of a proposed modification plan.

Approval records shall include:

- Plan identifier.
- Plan version.
- Plan integrity hash.
- Target website.
- Target environment.
- Approved resource scope.
- Approved operations.
- Risk classification.
- Requesting identity.
- Approving identity.
- Approval timestamp.
- Expiration timestamp.
- Verification requirements.
- Recovery requirements.

Approval validation shall confirm:

- Current approver authorization.
- Exact plan version and hash.
- Current website authorization.
- Current execution mode.
- Approval validity.
- Required independent review.
- Current security policy.

Changed plans shall invalidate
incompatible existing approvals.

The agent shall not approve its
own modification proposals.

## 28. Modification Safety

Before any external modification:

1. Validate website authorization.
2. Validate supported execution mode.
3. Validate exact approved plan.
4. Validate current resource state.
5. Validate required staging results.
6. Create required backup.
7. Verify recovery capability.
8. Capture baseline observations.
9. Validate regression test requirements.
10. Reserve execution resources.

During modification:

- Execute only registered operations.
- Enforce approved resource scope.
- Record operation identifiers.
- Detect concurrent changes.
- Stop unexpected modifications.
- Preserve actual observed results.

After modification:

- Re-scan affected resources.
- Compare baseline observations.
- Verify acceptance criteria.
- Run required regression checks.
- Record actual outcomes.

A successful API response from a CMS
does not establish successful
website optimization.

## 29. Backup and Recovery Security

Backup records shall identify:

- Affected website.
- Affected resources.
- Backup scope.
- Backup creation time.
- Storage reference.
- Integrity information.
- Recovery validation status.
- Retention requirements.

Recovery shall validate:

- Recovery authorization.
- Backup integrity.
- Current resource state.
- Supported recovery procedure.
- Concurrent modification conflicts.
- Available safety resources.

Recovery shall not overwrite unrelated
concurrent website changes.

Uncertain recovery outcomes shall
require human intervention.

## 30. AI Provider Security

AI provider access shall use a
controlled provider abstraction.

Required controls:

- Approved provider configuration.
- Restricted API credentials.
- Structured output validation.
- Sensitive input redaction.
- Request timeout.
- Token limits.
- Cost limits.
- Controlled retries.
- Usage tracking.
- Provider failure handling.

Provider data handling and retention
terms shall be reviewed before
sending client information.

AI-generated claims shall not be
presented as confirmed observations
without supporting evidence.

## 31. Resource and Cost Security

Execution budgets shall cover:

- Network requests.
- Crawled pages.
- Crawl depth.
- Browser resources.
- Tool invocations.
- Execution duration.
- AI provider calls.
- Input tokens.
- Output tokens.
- Estimated AI cost.

Budget reservation shall be atomic
where concurrent execution is supported.

Budget exhaustion shall stop new
discretionary operations.

Separately bounded safety resources
shall support necessary reconciliation
and authorized recovery.

Exact resource and cost limits shall
be approved before enabling the
dependent capabilities.

## 32. Agent Memory Security

Historical memory shall be:

- Project-scoped.
- Website-scoped.
- Evidence-supported.
- Access-controlled.
- Relevant to the current objective.
- Subject to retention policy.

Historical memory shall not contain:

- Unprotected credentials.
- Unrestricted executable instructions.
- Unauthorized client information.
- Unverified claims represented as facts.

Previous successful solutions shall
not automatically authorize new
website modifications.

The agent shall not autonomously
modify trusted policies or its own
security permissions.

## 33. Audit Logging

Security-relevant events shall include:

- Authentication success and failure.
- Session revocation.
- Permission changes.
- Website authorization changes.
- Execution creation.
- Policy decisions.
- Blocked operations.
- Tool invocations.
- Approval decisions.
- Modification operations.
- Verification results.
- Recovery operations.
- Credential access events.
- Budget exhaustion.
- Security incidents.

Audit records shall include:

- Event identifier.
- Actor reference.
- Project reference.
- Execution reference.
- Resource reference.
- Operation type.
- Authorization outcome.
- Concise decision reason.
- Correlation identifier.
- Timestamp.

Audit records shall not contain
private model reasoning or credentials.

## 34. Dependency Security

Dependency management shall use:

- pyproject.toml.
- uv.lock.
- Frontend package lock file.
- Reviewed dependency updates.
- Vulnerability scanning.
- License review.
- Trusted package sources.

Dependencies shall be installed only
when required by implementation.

Unnecessary dependencies shall
not be introduced.

Known critical vulnerabilities shall
be evaluated before deployment.

Dependency scanning does not guarantee
the absence of vulnerabilities.

## 35. Development Environment Security

Development controls:

- Dedicated project workspace.
- Dedicated Python virtual environment.
- Separate development database.
- Test credentials.
- Protected local configuration.
- No production credentials by default.
- Localhost binding where appropriate.
- Isolated test fixtures.
- Git secret protection.

Existing HRMS source code, configuration
and database shall remain separate.

Production website modifications shall
remain disabled during initial development.

## 36. Deployment Security

Production deployment shall require:

- HTTPS.
- Restricted network access.
- Approved runtime identities.
- Secure secret management.
- Controlled database access.
- Resource limits.
- Restricted worker permissions.
- Protected evidence storage.
- Health and readiness checks.
- Monitoring and alerting.
- Reviewed deployment configuration.

Containerized execution shall avoid
unnecessary privileged access.

Production security settings shall
not be inherited blindly from
development configuration.

## 37. Incident Management

Potential incident triggers:

- Unauthorized access attempt.
- Unexpected privileged operation.
- Credential exposure.
- Cross-project data access.
- Prohibited network request.
- Suspicious tool execution.
- Unexpected website modification.
- Failed recovery.
- Abnormal resource consumption.

Incident response:

1. Detect and record incident.
2. Stop affected unsafe operations.
3. Preserve authorized evidence.
4. Restrict affected credentials.
5. Assess affected resources.
6. Notify responsible personnel.
7. Perform authorized containment.
8. Perform supported recovery.
9. Verify restored security.
10. Document corrective actions.

The agent shall not conceal
security failures.

## 38. Security Policy Decision Order

Evaluate applicable conditions in
the following order:

1. Mandatory safety restrictions.
2. Authenticated identity.
3. Account and service identity status.
4. Project authorization.
5. Website authorization.
6. Execution mode.
7. Tool permission.
8. Approval validity.
9. Safety prerequisites.
10. Resource budget.
11. Operation eligibility.

Any failed mandatory condition
shall prevent the proposed operation.

## 39. Proposed Folder Structure

backend/app/core/security/
    authentication.py
    password_hasher.py
    session_manager.py
    network_policy.py
    secret_manager.py
    csrf.py
    security_headers.py
    redaction.py

backend/app/core/permissions/
    roles.py
    permissions.py
    policy_engine.py
    permission_validator.py
    scope_validator.py
    approval_validator.py

backend/app/agents/guardrails/
    output_validator.py
    budget_manager.py
    action_validator.py
    prompt_security.py
    safety_validator.py

backend/app/observability/
    audit_logger.py
    security_events.py

backend/tests/security/
    test_authentication.py
    test_session_security.py
    test_authorization.py
    test_project_isolation.py
    test_website_scope.py
    test_network_policy.py
    test_prompt_injection.py
    test_tool_security.py
    test_approval_security.py
    test_budget_security.py
    test_secret_redaction.py
    test_evidence_security.py
    test_modification_safety.py
    test_recovery_security.py

File names are proposed and shall
be refined during implementation.

## 40. Security Testing Requirements

SEC-TC-001: Reject invalid credentials.
SEC-TC-002: Reject expired session.
SEC-TC-003: Reject revoked session.
SEC-TC-004: Enforce authentication rate limits.
SEC-TC-005: Reject unauthorized role operation.
SEC-TC-006: Prevent privilege escalation.
SEC-TC-007: Reject cross-project access.
SEC-TC-008: Reject unauthorized website scan.
SEC-TC-009: Reject revoked website authorization.
SEC-TC-010: Reject prohibited URL scheme.
SEC-TC-011: Reject loopback destination.
SEC-TC-012: Reject private network destination.
SEC-TC-013: Reject prohibited IPv6 destination.
SEC-TC-014: Reject unsafe redirect.
SEC-TC-015: Prevent DNS rebinding bypass.
SEC-TC-016: Restrict browser network requests.
SEC-TC-017: Reject unregistered tool.
SEC-TC-018: Reject invalid tool arguments.
SEC-TC-019: Reject arbitrary executable action.
SEC-TC-020: Resist external prompt injection.
SEC-TC-021: Prevent credential exposure.
SEC-TC-022: Reject unsafe XML external entity.
SEC-TC-023: Enforce crawl resource limits.
SEC-TC-024: Enforce AI resource limits.
SEC-TC-025: Prevent concurrent budget overspending.
SEC-TC-026: Block read-only website modification.
SEC-TC-027: Reject unauthorized approval.
SEC-TC-028: Reject expired approval.
SEC-TC-029: Reject changed approved plan.
SEC-TC-030: Reject missing mandatory backup.
SEC-TC-031: Reject duplicate modification execution.
SEC-TC-032: Detect conflicting resource state.
SEC-TC-033: Detect functional regression.
SEC-TC-034: Validate authorized recovery.
SEC-TC-035: Escalate failed recovery.
SEC-TC-036: Prevent evidence path traversal.
SEC-TC-037: Prevent unauthorized report download.
SEC-TC-038: Prevent cross-project memory access.
SEC-TC-039: Prevent unauthorized scheduled execution.
SEC-TC-040: Protect audit records.
SEC-TC-041: Prevent sensitive error disclosure.
SEC-TC-042: Validate CSRF protection.
SEC-TC-043: Validate restricted CORS.
SEC-TC-044: Enforce request body limits.
SEC-TC-045: Validate dependency security review.

## 41. Security Release Gates

Phase 1: Read-Only Foundation

Required:

- Authentication.
- Authorization.
- Project isolation.
- Website scope enforcement.
- Network security.
- Registered tool validation.
- Crawl limits.
- Evidence protection.
- Audit logging.

Phase 2: Agent Intelligence

Additional requirements:

- Prompt injection protection.
- Structured AI output validation.
- AI provider security.
- Token and cost limits.
- Evidence-based decision validation.

Phase 3: Controlled Remediation

Additional requirements:

- Exact plan approval.
- Independent high-risk review.
- Staging validation.
- Backup validation.
- Modification authorization.
- Regression testing.
- Recovery verification.

Phase 4: Continuous Operations

Additional requirements:

- Scoped historical memory.
- Scheduled authorization validation.
- Monitoring security.
- Alert protection.
- Retention enforcement.

All applicable critical security tests
shall pass before enabling a capability.

Unresolved critical security failures
shall block the affected release.

## 42. Pending Architecture Decisions

- Final authentication mechanism.
- Session persistence implementation.
- Session expiration values.
- MFA implementation.
- Global role assignment schema.
- Service identity persistence.
- Network egress enforcement mechanism.
- Browser isolation implementation.
- Secret management provider.
- Data retention durations.
- API rate limits.
- AI cost limits.
- Audit storage and retention.
- Recovery resource budgets.
- Incident notification procedures.

Security-critical decisions shall be
resolved before enabling the
dependent functionality.

## 43. Approval Status

Draft - Pending architecture review.

This document defines proposed
security architecture and controls.

Creating this document does not
establish that authentication,
authorization, agent guardrails,
network protection or modification
safety controls are implemented.

Security claims shall be supported
by working implementation, automated
tests and appropriate security review.

