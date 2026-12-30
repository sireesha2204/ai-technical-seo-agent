# Agent Permission Matrix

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

## 2. Purpose

Define user permissions, agent autonomy boundaries,
website authorization, approval requirements and
security enforcement rules.

The agent shall operate with the minimum permissions
required to complete authorized operations.

## 3. Core Authorization Principles

- Deny access by default.
- Apply least-privilege permissions.
- Enforce project-level data isolation.
- Validate permissions on the backend.
- Separate AI reasoning from authorization.
- Separate read access from modification access.
- Revalidate permissions before sensitive operations.
- Do not infer authorization from natural language.
- Do not allow AI-generated instructions to grant access.
- Do not bypass mandatory approval requirements.

## 4. User Roles

### ROLE-001: System Administrator

Responsibilities:

- Manage system users.
- Manage role definitions.
- Configure system policies.
- Configure AI providers.
- Configure execution limits.
- Manage system-level integrations.
- Review authorized system audit records.

Restrictions:

System administration does not automatically grant
permission to modify every registered website.

Website-level authorization remains mandatory.

### ROLE-002: SEO Engineer

Responsibilities:

- Register authorized websites.
- Submit technical SEO goals.
- Start website audits.
- Review technical findings.
- Investigate root causes.
- Review issue priorities.
- Prepare remediation plans.
- Request modification approval.
- Configure permitted monitoring.
- Generate reports.
- Request recovery when required.

Restrictions:

- Cannot bypass approval.
- Cannot grant website ownership.
- Cannot modify system security policies.
- Cannot access unrelated projects.
- Cannot approve changes by default.

### ROLE-003: Website Administrator

Responsibilities:

- Establish website authorization.
- Configure website integrations.
- Grant permitted website-level access.
- Review proposed changes.
- Approve changes when authorized.
- Review backup and recovery procedures.
- Revoke website integration access.

Restrictions:

- Cannot bypass system safety policies.
- Cannot approve unrelated website changes.
- Cannot approve unsupported operations.

### ROLE-004: Manager

Responsibilities:

- Review website health.
- Review audit findings.
- Review business impact.
- Review execution progress.
- Start permitted audits.
- Review reports.
- Approve changes when explicitly authorized.

Restrictions:

- No unrestricted CMS access.
- No direct modification permission by default.
- No approval permission without explicit delegation.

### ROLE-005: Viewer

Responsibilities:

- View authorized dashboards.
- View authorized findings.
- View authorized reports.

Restrictions:

- Cannot start modifications.
- Cannot approve changes.
- Cannot configure integrations.
- Cannot manage user permissions.

## 5. Permission Registry

User and System Permissions:

- users.read
- users.manage
- roles.manage
- policies.read
- policies.manage
- system.configure
- system.audit.read

Website Permissions:

- website.register
- website.read
- website.configure
- website.authorization.verify
- website.authorization.revoke

Audit Permissions:

- audit.create
- audit.read
- audit.cancel
- crawl.execute
- findings.read
- findings.investigate
- findings.prioritize

Remediation Permissions:

- remediation.plan
- remediation.request
- remediation.approve
- remediation.reject
- remediation.execute

Recovery Permissions:

- backup.create
- backup.read
- rollback.request
- rollback.approve
- rollback.execute
- verification.execute

Integration Permissions:

- integration.configure
- integration.read
- integration.revoke

Monitoring Permissions:

- monitoring.read
- monitoring.configure
- monitoring.pause
- monitoring.execute

Reporting Permissions:

- reports.read
- reports.generate
- reports.export

Execution Permissions:

- execution.read
- execution.cancel
- execution.audit.read

Permission assignments shall be scoped to authorized
projects, websites and resources where applicable.

## 6. Agent Service Identity

The agent shall use a controlled service identity.

The agent service identity shall not inherit
unrestricted administrator permissions.

Effective agent permissions shall be determined by:

- Service identity permissions.
- Initiating user authorization.
- Website-level permissions.
- Registered tool capabilities.
- Current execution mode.
- Approved change scope.
- Mandatory security policies.
- Current execution budget.

All applicable authorization conditions must pass.

Scheduled monitoring shall use explicitly authorized
service permissions and website scope.

## 7. Agent Autonomy Levels

### AL-001: Independent Read-Only Execution

Permitted operations:

- Understand user goals.
- Prepare execution plans.
- Discover website URLs.
- Read robots.txt.
- Read XML sitemaps.
- Crawl authorized website pages.
- Inspect HTTP responses.
- Inspect HTML documents.
- Analyze metadata.
- Analyze canonical signals.
- Analyze links.
- Analyze structured data.
- Perform non-invasive security checks.
- Measure website performance.
- Collect technical evidence.
- Investigate root causes.
- Prioritize findings.
- Generate recommendations.
- Generate reports.
- Perform authorized scheduled monitoring.

Conditions:

- Website authorization is valid.
- Network destination is permitted.
- Crawl policies are satisfied.
- Execution limits are satisfied.
- No website modification is performed.

Individual approval is not required for every
permitted read-only technical operation.

### AL-002: Approval-Based Modification

Potentially supported operations:

- Update page title.
- Update meta description.
- Update image alt attributes.
- Apply approved image optimization.
- Update canonical configuration.
- Create supported redirects.
- Update supported structured data.
- Apply approved resource loading optimizations.

Conditions:

- A registered modification adapter exists.
- Website modification permission is available.
- Exact change plan is approved.
- Required backup is available.
- Recovery procedure is defined.
- Current state matches approved preconditions.
- Verification criteria are defined.

Approval is required before execution.

### AL-003: Restricted Modification

Potentially supported operations:

- Modify robots.txt.
- Modify site-wide indexing settings.
- Modify noindex configuration.
- Modify XML sitemap generation.
- Modify Elementor configuration.
- Modify theme configuration.
- Modify plugin configuration.
- Modify JavaScript or CSS delivery.
- Modify caching configuration.
- Modify server configuration.

Conditions:

- Explicit website authorization.
- Supported modification adapter.
- Detailed risk assessment.
- Additional authorized review.
- Required staging validation.
- Verified backup and recovery readiness.
- Approved verification and regression tests.

These operations shall remain unavailable until
their specific implementation and safety controls
have been validated.

### AL-004: Prohibited Operations

The agent shall not:

- Access unauthorized websites or resources.
- Bypass authentication.
- Bypass access restrictions.
- Expose API keys or passwords.
- Execute arbitrary AI-generated shell commands.
- Perform intrusive security exploitation.
- Modify unrelated website resources.
- Disable mandatory safety controls.
- Grant itself additional permissions.
- Reuse approval for unrelated changes.
- Perform unsupported destructive modifications.
- Delete production pages in the initial release.
- Perform uncontrolled self-modification.
- Modify its own security policies.
- Conceal execution failures.

These operations shall be blocked.

## 8. Website Authorization

Website registration alone shall not establish
ownership or modification permission.

Supported authorization methods may include:

- Verified DNS ownership challenge.
- Verified website ownership file.
- Authorized Search Console property access.
- Authorized CMS integration.
- Administrator-approved project authorization.

Each method shall establish only the permissions
that it can legitimately verify.

Search Console access does not automatically grant
CMS modification permission.

Authorization records shall include:

- Website ID.
- Project ID.
- Authorized identity.
- Authorization method.
- Authorized domain scope.
- Granted capabilities.
- Verification timestamp.
- Expiration when applicable.
- Revocation status.

## 9. Execution Modes

### MODE-001: READ_ONLY

Default execution mode.

Allowed:

- Website discovery.
- Website crawling.
- Technical analysis.
- Evidence collection.
- Root cause investigation.
- Recommendations.
- Reporting.
- Monitoring.

Not Allowed:

- Website content modifications.
- CMS configuration modifications.
- Production changes.

### MODE-002: STAGING_APPROVED

Allows supported and approved modifications
within an explicitly authorized staging environment.

Required:

- Valid staging authorization.
- Approved change plan.
- Required backup.
- Risk assessment.
- Verification criteria.
- Recovery procedure.

### MODE-003: PRODUCTION_APPROVED

Allows specifically supported production
modifications only when enabled by policy.

Required:

- Production modification capability enabled.
- Valid website modification permission.
- Valid plan-specific approval.
- Required staging verification.
- Verified recovery readiness.
- Current-state validation.
- Audit recording.
- Post-change verification.

Production execution shall remain disabled
during initial development.

## 10. Approval Requirements

Every website modification approval shall include:

- Approval ID.
- Project ID.
- Website ID.
- Target environment.
- Remediation plan ID.
- Remediation plan version.
- Exact affected resources.
- Proposed changes.
- Risk classification.
- Backup requirements.
- Recovery procedure.
- Verification criteria.
- Requesting user.
- Authorized approver.
- Approval timestamp.
- Expiration timestamp.
- Approval status.

Approval statuses:

- PENDING
- APPROVED
- REJECTED
- EXPIRED
- REVOKED
- INVALIDATED
- CONSUMED

Approval shall not be transferable between
unrelated plans, websites or environments.

High-risk changes require an independent
authorized reviewer.

Changed plans shall require renewed approval.

## 11. Modification Authorization Flow

1. Identify the technical issue.
2. Validate supporting evidence.
3. Prepare a remediation plan.
4. Classify modification risk.
5. Validate website modification permissions.
6. Present the exact proposed changes.
7. Obtain authorized approval.
8. Validate required staging results.
9. Validate backup and recovery readiness.
10. Revalidate current website state.
11. Execute only the approved operation.
12. Verify technical and functional outcomes.
13. Record the final result.

Any failed mandatory authorization check shall
block the affected modification.

## 12. Tool Permission Enforcement

Every registered tool shall declare:

- Tool ID.
- Tool version.
- Supported operations.
- Required permissions.
- Allowed execution modes.
- Allowed target types.
- Input schema.
- Output schema.
- Risk classification.
- Resource limits.
- Approval requirements.

The tool execution layer shall independently
validate these requirements.

The LLM shall not directly invoke unrestricted
network, shell, database or CMS operations.

## 13. WordPress and Elementor Integration

Potential supported capabilities:

- Read authorized page information.
- Read supported SEO metadata.
- Read supported media information.
- Inspect relevant configuration.
- Update explicitly supported metadata.
- Apply approved media optimization.
- Execute supported configuration changes.

Restrictions:

- Use dedicated integration credentials.
- Avoid unrestricted administrator credentials.
- Use documented CMS interfaces.
- Store credentials securely.
- Validate each modification target.
- Preserve existing page design and functionality.
- Require backup and verification.
- Do not modify unsupported Elementor data.
- Do not install plugins automatically.
- Do not edit themes or plugin files directly
  during the initial release.

WordPress and Elementor write capabilities shall
remain disabled until validated adapters exist.

## 14. Credential Management

Requirements:

- Store credentials in approved secret storage.
- Never include credentials in AI prompts.
- Never expose credentials in reports.
- Never expose credentials in application logs.
- Use scoped integration credentials.
- Support credential revocation.
- Support credential rotation.
- Validate credential availability before use.

The agent shall receive only the capability
required to invoke an authorized tool.

## 15. Network Authorization

Requirements:

- Validate URL schemes.
- Validate destination hostnames.
- Validate resolved network addresses.
- Block prohibited private network destinations.
- Block loopback and link-local destinations.
- Block cloud metadata endpoints.
- Validate redirect destinations.
- Apply equivalent restrictions to browser requests.
- Prevent DNS rebinding through connection-time
  destination enforcement.
- Enforce network request limits.

External website links shall not automatically
expand the authorized crawl scope.

## 16. Backup and Rollback Permissions

Backup creation requires permission to read
and preserve the affected resource state.

Rollback requires:

- Authorized recovery scope.
- Valid backup reference.
- Supported recovery operation.
- Current-state validation.
- Required recovery permission.
- Post-recovery verification.

An approved change plan may include explicitly
authorized automatic rollback conditions.

Rollback shall not overwrite unrelated concurrent
changes without appropriate review.

## 17. Permission Revocation

When website or user access is revoked:

- Prevent new unauthorized operations.
- Revalidate queued operations.
- Stop affected active execution safely.
- Invalidate affected pending approvals.
- Prevent unauthorized execution resumption.
- Record the revocation event.
- Preserve permitted audit history.

Uncertain modification states shall be reconciled
before any further authorized execution.

## 18. Permission Audit Records

Every significant authorization decision shall record:

- Authorization decision ID.
- User or service identity.
- Project ID.
- Website ID.
- Execution ID.
- Requested operation.
- Target resource.
- Required permissions.
- Effective permissions.
- Approval reference when applicable.
- Policy decision.
- Decision timestamp.
- Allow or deny result.
- Denial reason when applicable.

Audit records shall not expose credentials.

## 19. Required Permission Tests

- Authorized website registration.
- Unauthorized website registration.
- Valid read-only audit.
- Cross-project access attempt.
- Viewer modification attempt.
- SEO engineer approval attempt.
- Missing website modification permission.
- Missing approval.
- Rejected approval.
- Expired approval.
- Revoked approval.
- Changed remediation plan.
- Unauthorized approver.
- Production modification disabled.
- Missing backup.
- Unsupported CMS modification.
- Arbitrary command execution attempt.
- Credential exposure attempt.
- Prohibited network destination.
- Unauthorized redirect destination.
- Browser network policy violation.
- Permission revocation during execution.
- Duplicate modification attempt.
- Unauthorized rollback.
- Authorized and verified rollback.

## 20. Initial Development Configuration

AGENT_EXECUTION_MODE=read_only
REQUIRE_HUMAN_APPROVAL=true
ALLOW_PRODUCTION_CHANGES=false

These settings must be enforced by backend
authorization and execution policies.

Configuration values alone do not provide
security enforcement.

## 21. Approval Status

Draft - Pending stakeholder review.

Role assignments, permission names, authorization
methods and execution modes are proposed designs.

Actual permission enforcement, CMS integrations,
credential management and security tests shall
be implemented incrementally.

