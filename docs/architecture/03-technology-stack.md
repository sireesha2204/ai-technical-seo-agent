# Technology Stack Specification

## 1. Document Information

Project: AI-Powered Autonomous Technical SEO Engineer
Document ID: SEO-ARCH-003
Version: 0.1.0
Status: Draft

Related Documents:

- 01-high-level-design.md
- 02-low-level-design.md
- Requirements Traceability Matrix

## 2. Purpose

Define the selected and proposed technologies,
frameworks, libraries, infrastructure components
and development standards for the project.

Technology selection shall support incremental
development, maintainability, security,
testability and controlled operational costs.

## 3. Technology Selection Principles

- Prefer mature and maintainable technologies.
- Prefer open-source components where suitable.
- Avoid unnecessary dependencies.
- Maintain explicit component boundaries.
- Avoid unnecessary provider lock-in.
- Support automated testing.
- Support secure configuration.
- Support incremental deployment.
- Validate dependency compatibility.
- Review software licenses.
- Track dependency vulnerabilities.
- Introduce dependencies only when required.

## 4. Development Environment

Operating System:
Windows 11.

Development IDE:
Visual Studio Code.

Backend Runtime:
Python 3.12.

Project Environment:
Dedicated Python virtual environment.

Dependency Manager:
uv.

Dependency Configuration:
pyproject.toml.

Dependency Lock File:
uv.lock.

Version Control:
Git.

Repository Hosting:
GitHub.

Frontend Runtime:
A supported Node.js LTS release compatible
with the selected frontend dependencies.

The existing system Python installation and
unrelated HRMS projects shall remain unchanged.

## 5. Backend Technology Stack

### Python

Selection:
Python 3.12.

Purpose:

- Application development.
- Technical SEO analysis.
- AI provider integration.
- Workflow execution.
- Background processing.
- Automated testing.

Python compatibility shall be maintained within
the configured project version range.

### FastAPI

Purpose:

- REST API development.
- Request validation.
- Response serialization.
- API documentation.
- Dependency injection.
- Application lifecycle management.

Package:
fastapi.

### Uvicorn

Purpose:

- ASGI application execution.
- Local development server.
- Backend runtime integration.

Package:
uvicorn.

### Pydantic

Purpose:

- API schemas.
- Domain input validation.
- Agent output validation.
- Tool argument validation.
- Structured result contracts.

Package:
pydantic.

### Pydantic Settings

Purpose:

- Environment configuration.
- Typed application settings.
- Secure default configuration.
- Configuration validation.

Package:
pydantic-settings.

## 6. Frontend Technology Stack

### React

Purpose:

- Interactive application interface.
- Website management.
- AI agent interaction.
- Technical findings display.
- Execution progress.
- Approval interface.
- Reporting interface.

### TypeScript

Purpose:

- Typed frontend contracts.
- Improved maintainability.
- Compile-time validation.
- Safer API integration.

### Vite

Purpose:

- Frontend development server.
- Frontend build process.
- Development tooling.

### Tailwind CSS

Status:
Proposed styling approach.

Purpose:

- Consistent interface styling.
- Responsive layouts.
- Reusable design patterns.

### React Router

Purpose:

- Application navigation.
- Protected interface routes.
- Website-specific pages.
- Execution and report pages.

### TanStack Query

Status:
Proposed.

Purpose:

- API data fetching.
- Request caching.
- Execution status polling.
- Server-state management.

Frontend route protection shall not replace
backend authorization enforcement.

## 7. Agent Intelligence Stack

### LangGraph

Status:
Selected candidate pending implementation spike.

Purpose:

- Stateful agent orchestration.
- Conditional workflow transitions.
- Bounded investigation loops.
- Human approval waiting states.
- Workflow checkpoints.
- Controlled execution resumption.

The initial read-only foundation may use
deterministic Python workflows.

LangGraph shall be introduced when advanced
orchestration requirements justify it.

Persistent execution behavior shall be
validated before production use.

### LLM Provider Abstraction

Purpose:

- Provider-independent AI integration.
- Structured model responses.
- Usage tracking.
- Timeout management.
- Error normalization.
- Supported provider substitution.

Supported provider candidates:

- Ollama.
- OpenAI.
- Anthropic.
- Google Gemini.
- Mock provider for automated tests.

Only the selected provider SDK shall be
installed during the corresponding integration.

The agent shall not directly execute
unvalidated provider-generated instructions.

## 8. AI Model Selection Strategy

Model selection shall consider:

- Structured output reliability.
- Goal interpretation accuracy.
- Diagnostic reasoning quality.
- Tool selection accuracy.
- Response latency.
- Context capacity.
- API cost.
- Local hardware requirements.
- Data privacy requirements.
- Provider availability.

Initial development:

- Deterministic technical tools.
- Mock LLM provider.
- Controlled evaluation datasets.

Local model evaluation:

- Evaluate available RAM.
- Evaluate processor capabilities.
- Evaluate GPU availability.
- Evaluate model memory requirements.
- Evaluate structured output reliability.

Cloud model evaluation:

- Evaluate supported model capabilities.
- Evaluate actual provider pricing.
- Evaluate data processing requirements.
- Evaluate rate limits.
- Evaluate reliability and latency.

Final model selection shall follow measured
evaluation results rather than model popularity.

## 9. Website Discovery and Crawling

### HTTPX

Purpose:

- Synchronous and asynchronous HTTP requests.
- HTTP response inspection.
- Header collection.
- Controlled network operations.

Package:
httpx.

Required application controls:

- Destination authorization.
- SSRF protection.
- DNS rebinding protection.
- Redirect validation.
- Response size limits.
- Request timeouts.
- Per-host rate limits.
- Request budget enforcement.

Automatic redirects shall not bypass
destination validation.

### Protego

Status:
Proposed robots.txt parser.

Purpose:

- Parse crawler directives.
- Evaluate applicable user-agent rules.
- Support robots policy enforcement.

Package:
protego.

Robots handling shall be tested against
supported crawler directive scenarios.

### URL Handling

Preferred components:

- Python urllib.parse.
- Validated URL schemas.
- Explicit normalization rules.

URL normalization shall not silently change
the semantic meaning of target URLs.

## 10. HTML and XML Analysis

### BeautifulSoup

Purpose:

- HTML parsing.
- Metadata extraction.
- Heading extraction.
- Link extraction.
- Image attribute extraction.
- Canonical extraction.
- Structured data extraction.

Package:
beautifulsoup4.

### lxml

Purpose:

- Efficient HTML parsing.
- XML sitemap parsing.
- Sitemap index processing.
- Structured XML extraction.

Package:
lxml.

XML processing shall:

- Disable unsafe external entity resolution.
- Prevent unauthorized network retrieval.
- Enforce document size limits.
- Enforce parsing resource limits.

### Standard Python Libraries

Use standard library components where suitable:

- json
- re
- urllib.parse
- datetime
- pathlib
- hashlib
- uuid
- logging
- asyncio
- enum
- typing
- dataclasses

Additional dependencies shall require
a documented implementation need.

## 11. Browser Automation

### Playwright

Purpose:

- Browser rendering.
- DOM inspection.
- JavaScript-rendered content analysis.
- Network observation.
- Browser console inspection.
- Screenshot capture.
- Functional regression testing.

Package:
playwright.

Initial browser:
Chromium.

Browser execution shall enforce:

- Isolated browser contexts.
- Network destination restrictions.
- Navigation timeouts.
- Resource budgets.
- Controlled browser permissions.
- Safe download handling.
- Browser context cleanup.

Browser request interception alone shall not
be treated as complete network isolation.

Production browser workers shall use suitable
process and network-level restrictions.

## 12. Performance Measurement

### Lighthouse

Purpose:

- Laboratory performance measurement.
- LCP analysis.
- CLS analysis.
- Resource loading diagnostics.
- Performance opportunities.
- Supported technical audits.

Runtime:
Node.js and compatible Chromium or Chrome.

The Lighthouse adapter shall:

- Use controlled executable arguments.
- Enforce execution timeouts.
- Validate target URLs.
- Validate output schemas.
- Record measurement configuration.
- Record tool version.
- Enforce browser network restrictions.

Lighthouse laboratory results shall not be
represented as actual field measurements.

### PageSpeed Insights API

Status:
Optional external integration.

Purpose:

- Retrieve supported performance audit data.
- Retrieve available field data.
- Support comparative investigation.

API availability, quotas and costs shall
be verified before integration.

### Chrome UX Report

Status:
Optional external integration.

Purpose:

- Retrieve available real-user experience data.
- Evaluate available Core Web Vitals data.

Unavailable field data shall be reported
as unavailable rather than fabricated.

### Google Search Console

Status:
Optional authorized integration.

Purpose:

- Retrieve supported search performance data.
- Retrieve supported URL inspection information.
- Compare technical indexability observations
  with available Google indexing information.

Search Console authorization does not grant
CMS modification permissions.

## 13. Database Technology

### PostgreSQL

Selection:
Primary persistent database.

Purpose:

- User and project data.
- Website authorization records.
- Execution state.
- Technical findings.
- Evidence metadata.
- Remediation plans.
- Approval records.
- Monitoring schedules.
- Audit history.

### SQLAlchemy

Purpose:

- Database interaction.
- Persistence mappings.
- Transaction management.
- Repository implementations.

Package:
sqlalchemy.

### PostgreSQL Driver

Proposed package:
psycopg.

Purpose:

- PostgreSQL database connectivity.

### Alembic

Purpose:

- Database schema migrations.
- Versioned database changes.
- Controlled schema upgrades.

Package:
alembic.

Database credentials shall not be committed
to version control.

The SEO Agent database shall remain separate
from the existing HRMS database.

## 14. Evidence Storage

Initial implementation:

- Controlled local filesystem storage.
- Database-backed evidence metadata.
- Project-scoped storage references.

Future implementation:

- Supported object storage.
- Access-controlled retrieval.
- Configurable retention policies.

Stored evidence may include:

- Technical observations.
- HTML excerpts.
- Screenshots.
- Performance reports.
- Verification results.
- Authorized backup references.

Storage requirements:

- Safe generated storage identifiers.
- Path traversal prevention.
- File size limits.
- Sensitive data redaction.
- Authorized retrieval.
- Retention enforcement.
- Integrity validation where applicable.

Untrusted HTML evidence shall not be rendered
as executable application content.

## 15. Background Processing

### Initial Development

Use a simple controlled execution mechanism
for short development workflows.

In-memory background processing shall not
be represented as durable execution.

### Celery

Status:
Proposed for later worker architecture.

Purpose:

- Long-running audit processing.
- Background task execution.
- Scheduled monitoring.
- Worker workload management.

### Redis

Status:
Proposed for later infrastructure.

Purpose:

- Task broker where applicable.
- Temporary coordination.
- Controlled caching.

PostgreSQL shall remain the authoritative
source for durable execution records.

Worker processing shall support:

- Duplicate task handling.
- Bounded retries.
- Cancellation checks.
- Execution state persistence.
- Safe interruption recovery.
- Resource limits.

Native Windows worker compatibility shall
be evaluated before Celery integration.

Linux containers or WSL2 may be used
for supported worker development.

## 16. Security Technology

### Authentication

Proposed approach:

- Established authentication mechanisms.
- Secure password hashing when local
  password authentication is required.
- Short-lived authentication credentials.
- Secure session or token handling.

Proposed password hashing package:
argon2-cffi.

Final authentication design shall be defined
in the security architecture document.

### Authorization

Application-controlled authorization:

- Role-based access control.
- Project-level permissions.
- Website-level authorization.
- Tool-level permissions.
- Service identity permissions.
- Approval-specific authorization.

### Network Security

Required controls:

- Allowed protocol validation.
- Destination scope validation.
- Private and prohibited network blocking.
- Redirect validation.
- Connection-level destination enforcement.
- DNS rebinding protection.
- Browser network isolation.

### Secret Management

Development:

- Local environment variables.
- Ignored .env files.
- Non-sensitive .env.example templates.

Production:

- Managed secret storage.
- Scoped integration credentials.
- Credential rotation.
- Restricted secret access.

Secrets shall not appear in:

- Git repositories.
- AI prompts.
- Application logs.
- Generated reports.
- Agent memory.

## 17. CMS Integration Technology

Initial release:
No CMS modification adapters enabled.

Future supported integration:

- WordPress REST API.
- Validated SEO metadata adapters.
- Validated media adapters.
- Supported configuration interfaces.

Each adapter shall declare:

- Supported operations.
- Required permissions.
- Supported resource types.
- Side-effect classification.
- Backup requirements.
- Verification requirements.
- Recovery capabilities.

Elementor and SEO plugin modifications shall
require separately validated integration
contracts and compatibility checks.

The agent shall not assume that WordPress
REST API access supports every website change.

## 18. Testing Technology

### Pytest

Purpose:

- Unit testing.
- Integration testing.
- Contract testing.
- Security testing.
- Agent evaluation testing.

### pytest-asyncio

Purpose:

- Asynchronous Python test execution.

### pytest-cov

Purpose:

- Code coverage measurement.

### Playwright Test

Status:
Proposed for frontend and browser
end-to-end testing.

Purpose:

- Application interface testing.
- Supported browser regression testing.
- User workflow validation.

### HTTP Mocking

Proposed package:
respx.

Purpose:

- Controlled HTTPX test responses.
- Network failure simulation.
- Redirect scenario testing.
- Rate limiting scenario testing.

Tests shall use controlled fixtures where
possible rather than depending on live websites.

## 19. Code Quality Technology

### Ruff

Purpose:

- Python linting.
- Import organization.
- Formatting.
- Selected security-oriented checks.

### Mypy

Purpose:

- Static Python type checking.

### Pre-commit

Purpose:

- Automated repository quality checks.
- Early detection of selected code issues.

### EditorConfig

Purpose:

- Consistent editor formatting settings.

The existing project quality configuration
shall remain the initial engineering standard.

## 20. Observability Technology

Initial implementation:

- Python logging.
- Structured execution events.
- Correlation identifiers.
- Database-backed audit records.

Future candidates:

- OpenTelemetry.
- Prometheus-compatible metrics.
- Grafana dashboards.

Advanced monitoring dependencies shall be
introduced only when operational requirements
justify them.

## 21. Deployment Technology

### Git and GitHub

Purpose:

- Version control.
- Change tracking.
- Code review.
- Repository management.

### Docker

Purpose:

- Consistent runtime environments.
- Application containerization.
- Database development environments.
- Browser and worker isolation.

### Docker Compose

Purpose:

- Local multi-component development.
- Backend and database coordination.
- Future worker and cache coordination.

### GitHub Actions

Purpose:

- Automated lint checks.
- Automated type checks.
- Automated tests.
- Dependency checks.
- Build validation.

Production hosting provider:
Not yet selected.

Hosting selection shall consider cost,
security, browser support, background worker
support, persistent storage and reliability.

## 22. Dependency Installation Plan

Stage 0: Existing Development Foundation

Already configured:

- ruff
- pytest
- pytest-cov
- pytest-asyncio
- mypy
- pre-commit

Stage 1: Backend Foundation

Planned packages:

- fastapi
- uvicorn
- pydantic
- pydantic-settings

Stage 2: Safe Technical Tool Foundation

Planned packages:

- httpx
- beautifulsoup4
- lxml
- protego

Stage 3: Persistence Foundation

Planned packages:

- sqlalchemy
- psycopg
- alembic

Stage 4: Browser and Performance

Planned components:

- playwright
- Chromium browser
- Lighthouse
- Compatible Node.js runtime

Stage 5: Agent Intelligence

Planned components:

- langgraph
- Selected AI provider SDK
- Provider-independent adapter
- Mock provider

Stage 6: Authentication and Integrations

Planned components:

- Selected authentication dependencies
- argon2-cffi when applicable
- Authorized external API adapters

Authentication and authorization controls
required by earlier stages shall be introduced
before exposing those capabilities.

Stage 7: Background Processing

Proposed components:

- celery
- redis
- Supported worker runtime

Stage 8: Production Infrastructure

Proposed components:

- Docker
- GitHub Actions
- Secure secret management
- Production evidence storage
- Operational monitoring

Installation order shall respect actual
component dependencies and safety gates.

## 23. Dependency Management Rules

All Python dependencies shall be managed
through uv and pyproject.toml.

Required practices:

- Maintain uv.lock.
- Review dependency additions.
- Validate supported Python versions.
- Validate package compatibility.
- Review package licenses.
- Review known vulnerabilities.
- Run automated tests after updates.
- Avoid uncontrolled dependency upgrades.

Frontend dependencies shall use package.json
and a committed package-lock.json.

CI shall use locked dependency installation.

Production deployments shall not install
unreviewed dependency versions automatically.

## 24. Cost Management

Initial development shall prioritize
free and open-source components.

Potential operational costs:

- Cloud AI API usage.
- Hosting.
- Database hosting.
- Evidence storage.
- Browser worker resources.
- Network usage.
- Monitoring services.

AI cost controls:

- Use deterministic tools for factual checks.
- Avoid unnecessary model calls.
- Limit model input context.
- Enforce output token limits.
- Enforce per-execution AI budgets.
- Record actual provider usage.
- Reuse valid evidence where appropriate.
- Stop when configured budgets are exhausted.

Local AI inference avoids per-token API fees
but still consumes hardware and electricity.

## 25. Technology Compatibility Review

Known development environment:

- Windows 11.
- Python 3.12.10 project environment.
- VS Code.
- Git.
- uv.
- Node.js installed.

Compatibility actions:

- Validate all Python package dependencies
  against Python 3.12.
- Select a supported Node.js LTS release
  before frontend scaffolding.
- Validate browser installation requirements.
- Validate Lighthouse runtime compatibility.
- Validate PostgreSQL driver compatibility.
- Evaluate local AI hardware requirements.
- Validate Linux worker runtime requirements.

Exact application dependency versions shall
be resolved and locked during implementation.

## 26. Technology Decision Summary

Selected baseline:

- Python 3.12.
- FastAPI.
- Pydantic.
- React.
- TypeScript.
- Vite.
- HTTPX.
- BeautifulSoup.
- lxml.
- PostgreSQL.
- SQLAlchemy.
- Alembic.
- Playwright.
- Lighthouse.
- uv.
- Pytest.
- Ruff.
- Mypy.
- Git.

Proposed or conditional components:

- LangGraph.
- Protego.
- Tailwind CSS.
- TanStack Query.
- Ollama.
- Cloud AI provider SDK.
- Celery.
- Redis.
- Docker.
- OpenTelemetry.
- Prometheus.
- Grafana.
- CMS integrations.

Conditional components shall be validated
before production adoption.

## 27. Approval Status

Draft - Pending architecture review.

This document defines the selected baseline
and proposed technology candidates.

It does not establish that application
dependencies have been installed or tested.

Final technology versions, provider selection
and production infrastructure decisions shall
be recorded in the appropriate Architecture
Decision Records.

