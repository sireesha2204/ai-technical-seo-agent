# AI Technical SEO Agent - Security Foundation

## 1. Purpose

Provide deterministic safety boundaries for AI agent operations.

## 2. Release Status

Development foundation.
Read-only execution mode.
Production website modifications are disabled.
Local quality gate results must be verified before release.

## 3. Foundation Components

- Security Models
- Policy Engine
- URL Validation Engine
- Network Security Engine
- Website Scope Validator
- Execution Budget Manager
- Human Approval Policy
- Central Guardrails Engine
- Integrated Security Tests

## 4. Security Principles

- Deny by default.
- Least privilege.
- Explicit website authorization.
- Project-level access control.
- Deterministic security decisions.
- AI cannot override security policies.
- Bounded resource consumption.
- Human approval for future supported modifications.
- Independent approval.
- Evidence-based decisions.
- Fail closed when validation fails.

## 5. Current Execution Restrictions

- Website modifications are disabled.
- Recovery operations are disabled.
- Unauthorized website origins are blocked.
- Direct IP addresses are blocked.
- Non-standard network ports are blocked.
- Restricted DNS destinations are blocked.
- Expired or revoked approvals are rejected.
- Valid approval cannot override read-only policy.

## 6. Initial Execution Budget

| Resource | Default |
|---|---|
| Maximum pages | 100 |
| Maximum crawl depth | 3 |
| Network requests | 300 |
| Execution time | 900 seconds |
| Total retries | 20 |
| AI calls | 25 |
| Tool calls | 500 |
| Replanning attempts | 3 |

These are initial development limits.
Actual enforcement requires integration with agent tools.

## 7. Outstanding Security Requirements

- Actual user authentication.
- Database-backed authorization.
- Trusted execution identity and website scope.
- Connection-level SSRF protection.
- DNS rebinding prevention.
- DNS resolution timeout.
- Secure redirect handling.
- Network egress restrictions.
- Secure browser isolation.
- Robots.txt enforcement.
- Per-host request rate limiting.
- Atomic resource reservation.
- Persistent execution budgets.
- AI token and cost limits.
- Registered tool enforcement.
- Prompt injection protection.
- Cryptographic remediation plan digest.
- Persistent approval records.
- Atomic approval consumption.
- Backup and rollback implementation.
- Dependency vulnerability scanning.
- Static type checking.
- Production security testing.

## 8. Mandatory Release Restrictions

Live crawling must remain disabled until secure network
transport and required authorization controls are implemented.

Website modifications must remain disabled until approval,
backup, staging, verification and recovery controls are ready.

Passing foundation tests does not establish production readiness.

## 9. Quality Gate

- Ruff formatting.
- Ruff lint checks.
- Dependency lock verification.
- Automated unit tests.
- Integrated security tests.
- Regression testing.
- Minimum overall coverage: 80 percent.
- Zero failed mandatory tests.

Actual results must be recorded from the local test execution.

## 10. Known Technical Debt

Review the Starlette TestClient HTTPX deprecation warning.
Do not change dependencies without compatibility testing.

## 11. Next Development Phase

PostgreSQL Database Foundation.
SQLAlchemy ORM.
Alembic migrations.
Persistent identity and project authorization.
