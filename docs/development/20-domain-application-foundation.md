# Step 20: Domain and Application Foundation

## 1. Development Status

Date: 2027-01-02

Implementation status: Completed within defined foundation scope.

Quality verification: Passed.

GitHub checkpoint: Pending commit and push.

## 2. Objective

Establish a secure, maintainable and persistence-independent
domain and application foundation for the AI Technical SEO Agent.

## 3. Implemented Components

### Domain Foundation

- Domain exceptions and value objects.
- Project, website and execution scope validation.
- User identity and project membership rules.
- Website registration and authorization rules.
- Crawl configuration and resource limit validation.
- Crawl prerequisite evaluation.

### Workflow Foundation

- Canonical execution states.
- Structured workflow events.
- Read-only transition validation.
- Execution state version guards.
- Completion and interruption controls.
- Bounded retry and replanning rules.
- Integrated workflow transition coordinator.

### Repository Foundation

- Seven persistence-independent repository contracts.
- SQLAlchemy repository implementations.
- Project and website scope isolation.
- Explicit domain mapping.
- Read-only execution snapshot retrieval.

### Transaction Management

- Unit of Work contract and factory.
- Shared database sessions across repositories.
- Explicit commit and rollback.
- Transaction cleanup and failure handling.
- Independent transaction lifecycle.

### Application Services

- User identity resolution.
- Project membership and access evaluation.
- Scoped website lookup.
- Website read authorization evaluation.
- Crawl configuration validation.
- Crawl eligibility evaluation.
- Guarded workflow transition preparation.

### API Schema Foundation

- Strict request and response contracts.
- UUID and version validation.
- User and project schemas.
- Website and authorization schemas.
- Crawl configuration and eligibility schemas.
- Execution status schemas.
- Explicit response mapping.
- Request validation error sanitization.
- FastAPI boundary integration tests.

## 4. Verification Results

| Verification | Result |
|---|---|
| Default automated tests | 1142 passed |
| Live PostgreSQL tests | 115 passed |
| Combined test count | 1257 |
| Test failures | 0 |
| Coverage | 96.15% |
| Minimum required coverage | 80% |
| Dependency lock | 56 packages resolved |
| Ruff linting | Passed |
| Ruff formatting | 198 files already formatted |

The default test run intentionally skips 115 live PostgreSQL
tests. Those tests are executed using the dedicated database
test runner.

One existing Starlette TestClient deprecation warning remains.

## 5. Security Controls

- Fail-closed domain and policy validation.
- Explicit project and resource scope.
- Membership expiration and revocation checks.
- Website authorization evaluation.
- Mandatory robots.txt configuration.
- Read-only execution restrictions.
- Rejection of client-supplied trusted control flags.
- Sensitive response field exclusion.
- Explicit transaction boundaries.

## 6. Remaining Implementation

- Actual user authentication and session management.
- Authenticated business API endpoints.
- Actual website ownership verification.
- Runtime DNS and HTTP transport safety.
- Real crawler and technical SEO skills.
- Durable workflow state transitions.
- Atomic budget reservations and worker ownership.
- Live workflow service integration verification.
- Remaining repositories and write operations.
- AI provider integration and diagnostic capabilities.
- Reporting, controlled remediation and frontend.
- Production deployment and security acceptance.

Schema validation and crawl eligibility evaluation do not
constitute reusable authorization permits.

## 7. Architecture Decisions

Domain entities remain independent of SQLAlchemy and FastAPI.

API schemas use explicit field mappings instead of unrestricted
serialization of internal domain or persistence objects.

Repositories do not independently commit transactions.

Workflow transition proposals do not automatically update
persisted execution state.

No database schema migration was introduced in this foundation stage.

## 8. Definition of Done

- Foundation implementation completed.
- Automated tests passed.
- Live database integration tests passed.
- Coverage threshold exceeded.
- Dependency lock verification passed.
- Code quality and formatting checks passed.
- Implementation limitations documented.
- Git staging, commit and remote verification pending.

This checkpoint represents completion of the defined development
foundation, not production readiness of the complete system.
