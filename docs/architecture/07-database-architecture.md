# Database Architecture Specification

## 1. Document Information

Project: AI-Powered Autonomous Technical SEO Engineer
Document ID: SEO-ARCH-007
Version: 0.1.0
Status: Draft
Database Engine: PostgreSQL
ORM: SQLAlchemy
Migration Tool: Alembic

## 2. Purpose

Define the persistent data architecture required
for technical SEO analysis, agent intelligence,
workflow execution, evidence management,
approval-controlled remediation, recovery,
historical context and operational monitoring.

## 3. Architecture Principles

- Explicit relational data models.
- Project-level data isolation.
- Website-level authorization.
- Strong referential integrity.
- Versioned execution plans.
- Durable execution checkpoints.
- Controlled database transactions.
- Secure credential handling.
- Evidence traceability.
- Auditable modifications.
- Incremental schema development.
- Configurable retention.
- Reliable interruption recovery.

## 4. Database Separation

Proposed development database:

seo_agent_dev

Proposed testing database:

seo_agent_test

Proposed production database:

seo_agent_prod

Each environment shall use separate credentials
and appropriate access restrictions.

The existing HRMS MySQL database shall not be
modified or reused by this project.

Production credentials shall not be available
to local development or automated test processes.

## 5. Common Data Conventions

Primary keys:

UUID.

Foreign keys:

Explicit relational constraints.

Date and time:

TIMESTAMPTZ with UTC application conventions.

Naming:

snake_case for tables and columns.

Flexible structured metadata:

JSONB with application schema validation.

Financial values:

NUMERIC with defined precision.

Common fields where applicable:

- id
- project_id
- created_at
- updated_at
- created_by
- version

Immutable event records shall not require
ordinary update timestamps or mutable versions.

Required fields shall use NOT NULL constraints.

Enumerated values shall use validated application
enums and appropriate database constraints.

## 6. Database Domain 1: Identity and Access

### Table 01: users

Purpose:
Store application user identities.

Columns:

- id UUID PRIMARY KEY
- full_name VARCHAR(150)
- email VARCHAR(254) UNIQUE
- password_hash TEXT NULL
- authentication_subject VARCHAR(255) NULL
- status VARCHAR(30)
- last_login_at TIMESTAMPTZ NULL
- created_at TIMESTAMPTZ
- updated_at TIMESTAMPTZ

Passwords shall never be stored in plaintext.

### Table 02: roles

Columns:

- id UUID PRIMARY KEY
- role_code VARCHAR(50) UNIQUE
- role_name VARCHAR(100)
- description TEXT
- scope_type VARCHAR(30)
- is_active BOOLEAN
- created_at TIMESTAMPTZ

Proposed roles:

- SYSTEM_ADMIN
- SEO_ENGINEER
- WEBSITE_ADMIN
- MANAGER
- VIEWER

### Table 03: permissions

Columns:

- id UUID PRIMARY KEY
- permission_code VARCHAR(100) UNIQUE
- description TEXT
- resource_type VARCHAR(50)
- action_type VARCHAR(50)
- created_at TIMESTAMPTZ

### Table 04: role_permissions

Columns:

- role_id UUID FK roles.id
- permission_id UUID FK permissions.id
- created_at TIMESTAMPTZ

Composite primary key:

role_id, permission_id.

### Table 05: projects

Columns:

- id UUID PRIMARY KEY
- project_name VARCHAR(150)
- description TEXT
- owner_user_id UUID FK users.id
- status VARCHAR(30)
- created_at TIMESTAMPTZ
- updated_at TIMESTAMPTZ

Project ownership shall not bypass explicit
website authorization requirements.

### Table 06: project_memberships

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- user_id UUID FK users.id
- role_id UUID FK roles.id
- status VARCHAR(30)
- granted_by UUID FK users.id
- granted_at TIMESTAMPTZ
- expires_at TIMESTAMPTZ NULL
- revoked_at TIMESTAMPTZ NULL

Membership assignments shall support
revocation and expiration.

Global administrative role assignment
shall be finalized in security architecture.

## 7. Database Domain 2: Website Management

### Table 07: websites

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- website_name VARCHAR(150)
- base_url TEXT
- normalized_origin TEXT
- cms_type VARCHAR(50) NULL
- environment VARCHAR(30)
- status VARCHAR(30)
- created_by UUID FK users.id
- created_at TIMESTAMPTZ
- updated_at TIMESTAMPTZ

Supported environments:

- DEVELOPMENT
- STAGING
- PRODUCTION

### Table 08: website_authorizations

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- website_id UUID FK websites.id
- authorization_method VARCHAR(50)
- authorized_scope JSONB
- allowed_operations JSONB
- evidence_reference TEXT
- authorization_status VARCHAR(30)
- verified_by UUID FK users.id NULL
- verified_at TIMESTAMPTZ NULL
- expires_at TIMESTAMPTZ NULL
- revoked_at TIMESTAMPTZ NULL
- created_at TIMESTAMPTZ

Registration shall not establish authorization.

### Table 09: website_configurations

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- website_id UUID FK websites.id
- configuration_version INTEGER
- crawl_max_pages INTEGER
- crawl_max_depth INTEGER
- request_timeout_seconds INTEGER
- requests_per_second NUMERIC
- respect_robots_txt BOOLEAN
- allowed_resource_origins JSONB
- execution_mode VARCHAR(30)
- configuration_data JSONB
- created_by UUID FK users.id
- created_at TIMESTAMPTZ

Website settings shall not override
mandatory global security restrictions.

### Table 10: integrations

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- website_id UUID FK websites.id NULL
- integration_type VARCHAR(50)
- provider_name VARCHAR(100)
- credential_reference TEXT
- granted_scopes JSONB
- integration_status VARCHAR(30)
- last_validated_at TIMESTAMPTZ NULL
- created_at TIMESTAMPTZ
- updated_at TIMESTAMPTZ

Credential references shall point to
approved secret management mechanisms.

## 8. Database Domain 3: Agent Execution

### Table 11: agent_goals

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- website_id UUID FK websites.id
- requested_by UUID FK users.id
- original_request TEXT
- intent_type VARCHAR(60)
- structured_objective JSONB
- user_constraints JSONB
- acceptance_criteria JSONB
- created_at TIMESTAMPTZ

Sensitive user input shall be redacted
or restricted according to policy.

### Table 12: agent_executions

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- website_id UUID FK websites.id
- goal_id UUID FK agent_goals.id
- initiated_by UUID FK users.id
- service_identity_reference TEXT
- parent_execution_id UUID NULL
- current_state VARCHAR(40)
- state_version INTEGER
- execution_mode VARCHAR(30)
- active_plan_version INTEGER NULL
- policy_version INTEGER
- cancellation_requested BOOLEAN
- final_outcome_reason TEXT NULL
- started_at TIMESTAMPTZ NULL
- completed_at TIMESTAMPTZ NULL
- created_at TIMESTAMPTZ
- updated_at TIMESTAMPTZ

Execution states shall follow the canonical
workflow state machine specification.

### Table 13: execution_plans

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- execution_id UUID FK agent_executions.id
- plan_version INTEGER
- objective JSONB
- plan_status VARCHAR(30)
- expected_outcomes JSONB
- resource_estimate JSONB
- plan_hash TEXT
- created_at TIMESTAMPTZ

Unique constraint:

execution_id, plan_version.

### Table 14: plan_steps

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- plan_id UUID FK execution_plans.id
- step_number INTEGER
- skill_code VARCHAR(50)
- operation_type VARCHAR(50)
- validated_input JSONB
- dependencies JSONB
- expected_result JSONB
- step_status VARCHAR(30)
- created_at TIMESTAMPTZ

Dependency references shall be validated
against the same execution plan.

### Table 15: workflow_transitions

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- execution_id UUID FK agent_executions.id
- previous_state VARCHAR(40)
- next_state VARCHAR(40)
- triggering_event VARCHAR(60)
- state_version INTEGER
- transition_reason TEXT
- policy_result JSONB
- actor_reference TEXT
- created_at TIMESTAMPTZ

Transition records shall be append-only
through normal application interfaces.

### Table 16: execution_checkpoints

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- execution_id UUID FK agent_executions.id
- checkpoint_version INTEGER
- workflow_state VARCHAR(40)
- plan_version INTEGER
- checkpoint_data JSONB
- integrity_hash TEXT
- created_at TIMESTAMPTZ

Unique constraint:

execution_id, checkpoint_version.

Checkpoints shall not contain credentials
or unrestricted executable instructions.

### Table 17: skill_executions

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- execution_id UUID FK agent_executions.id
- plan_step_id UUID FK plan_steps.id NULL
- skill_code VARCHAR(50)
- skill_version VARCHAR(30)
- operation_status VARCHAR(30)
- input_summary JSONB
- result_summary JSONB
- error_details JSONB NULL
- started_at TIMESTAMPTZ
- completed_at TIMESTAMPTZ NULL

### Table 18: tool_executions

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- execution_id UUID FK agent_executions.id
- skill_execution_id UUID FK skill_executions.id NULL
- tool_code VARCHAR(50)
- tool_version VARCHAR(30)
- operation_key TEXT
- operation_status VARCHAR(30)
- sanitized_arguments JSONB
- result_summary JSONB
- resource_usage JSONB
- error_details JSONB NULL
- started_at TIMESTAMPTZ
- completed_at TIMESTAMPTZ NULL

Operation keys shall support duplicate
delivery detection.

### Table 19: agent_decisions

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- execution_id UUID FK agent_executions.id
- plan_version INTEGER
- decision_type VARCHAR(50)
- proposed_action JSONB
- selected_action JSONB
- evidence_references JSONB
- confidence_level VARCHAR(20)
- risk_level VARCHAR(10)
- policy_result JSONB
- concise_rationale TEXT
- created_at TIMESTAMPTZ

Private model reasoning shall not be stored.

### Table 20: execution_budgets

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- execution_id UUID FK agent_executions.id
- resource_type VARCHAR(50)
- resource_limit NUMERIC
- reserved_amount NUMERIC
- consumed_amount NUMERIC
- resource_unit VARCHAR(30)
- version INTEGER
- updated_at TIMESTAMPTZ

Unique constraint:

execution_id, resource_type.

Budget reservations shall be atomic.

### Table 21: execution_events

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- execution_id UUID FK agent_executions.id
- event_type VARCHAR(60)
- event_sequence BIGINT
- event_data JSONB
- correlation_id UUID
- created_at TIMESTAMPTZ

Unique constraint:

execution_id, event_sequence.

## 9. Database Domain 4: Technical SEO

### Table 22: crawl_runs

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- execution_id UUID FK agent_executions.id
- website_id UUID FK websites.id
- crawl_status VARCHAR(30)
- crawl_configuration JSONB
- discovered_pages INTEGER
- processed_pages INTEGER
- failed_pages INTEGER
- started_at TIMESTAMPTZ
- completed_at TIMESTAMPTZ NULL

### Table 23: crawl_pages

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- crawl_run_id UUID FK crawl_runs.id
- requested_url TEXT
- normalized_url TEXT
- final_url TEXT NULL
- crawl_depth INTEGER
- http_status INTEGER NULL
- content_type VARCHAR(100) NULL
- response_time_ms INTEGER NULL
- response_size_bytes BIGINT NULL
- page_title TEXT NULL
- meta_description TEXT NULL
- canonical_url TEXT NULL
- robots_directives JSONB
- indexability_status VARCHAR(40)
- observation_status VARCHAR(30)
- observed_at TIMESTAMPTZ

Indexability observations shall not be
represented as confirmed Google indexing.

### Table 24: link_observations

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- source_page_id UUID FK crawl_pages.id
- destination_url TEXT
- normalized_destination TEXT
- link_type VARCHAR(30)
- anchor_text TEXT NULL
- rel_attributes JSONB
- observed_http_status INTEGER NULL
- validation_status VARCHAR(30)
- observed_at TIMESTAMPTZ

### Table 25: technical_findings

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- website_id UUID FK websites.id
- execution_id UUID FK agent_executions.id
- crawl_page_id UUID FK crawl_pages.id NULL
- issue_code VARCHAR(80)
- issue_category VARCHAR(50)
- issue_title TEXT
- issue_description TEXT
- affected_resource TEXT
- priority VARCHAR(10)
- confidence_level VARCHAR(20)
- finding_status VARCHAR(30)
- finding_fingerprint TEXT
- detected_at TIMESTAMPTZ
- updated_at TIMESTAMPTZ

Priority values:

P0, P1, P2, P3, P4.

Finding status candidates:

- SUSPECTED
- CONFIRMED
- UNRESOLVED
- REMEDIATION_PROPOSED
- RESOLVED
- REGRESSED
- DISMISSED

A confirmed finding shall reference
validated supporting evidence.

### Table 26: evidence_records

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- website_id UUID FK websites.id
- execution_id UUID FK agent_executions.id
- tool_execution_id UUID FK tool_executions.id NULL
- evidence_type VARCHAR(50)
- source_resource TEXT
- collection_method VARCHAR(100)
- tool_version VARCHAR(30)
- storage_reference TEXT NULL
- structured_observation JSONB NULL
- content_hash TEXT NULL
- content_size_bytes BIGINT NULL
- sensitivity_classification VARCHAR(30)
- retention_until TIMESTAMPTZ NULL
- collected_at TIMESTAMPTZ

Evidence storage references shall not be
unrestricted filesystem paths or public URLs.

### Table 27: finding_evidence

Columns:

- finding_id UUID FK technical_findings.id
- evidence_id UUID FK evidence_records.id
- relationship_type VARCHAR(30)
- created_at TIMESTAMPTZ

Composite primary key:

finding_id, evidence_id.

Cross-project associations shall be rejected.

### Table 28: performance_measurements

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- website_id UUID FK websites.id
- execution_id UUID FK agent_executions.id
- evidence_id UUID FK evidence_records.id
- page_url TEXT
- measurement_source VARCHAR(50)
- measurement_type VARCHAR(20)
- device_profile VARCHAR(30)
- performance_score NUMERIC NULL
- lcp_ms NUMERIC NULL
- inp_ms NUMERIC NULL
- cls NUMERIC NULL
- tbt_ms NUMERIC NULL
- ttfb_ms NUMERIC NULL
- measurement_configuration JSONB
- measurement_period JSONB NULL
- measured_at TIMESTAMPTZ

Measurement types:

- LAB
- FIELD

Unavailable metrics shall remain NULL.

Laboratory TBT shall not be stored or
presented as measured field INP.

### Table 29: diagnostic_hypotheses

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- finding_id UUID FK technical_findings.id
- hypothesis_description TEXT
- supporting_evidence JSONB
- contradicting_evidence JSONB
- confidence_level VARCHAR(20)
- hypothesis_status VARCHAR(30)
- diagnostic_iterations INTEGER
- created_at TIMESTAMPTZ
- updated_at TIMESTAMPTZ

Hypothesis statuses:

- PROPOSED
- INVESTIGATING
- SUPPORTED
- REJECTED
- INCONCLUSIVE

## 10. Database Domain 5: Remediation and Safety

### Table 30: remediation_plans

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- execution_id UUID FK agent_executions.id
- website_id UUID FK websites.id
- plan_version INTEGER
- plan_hash TEXT
- target_environment VARCHAR(30)
- risk_level VARCHAR(10)
- expected_benefits JSONB
- expected_regressions JSONB
- verification_criteria JSONB
- recovery_requirements JSONB
- plan_status VARCHAR(30)
- created_at TIMESTAMPTZ

Approved plan versions shall be immutable.

### Table 31: remediation_steps

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- remediation_plan_id UUID FK remediation_plans.id
- finding_id UUID FK technical_findings.id NULL
- step_number INTEGER
- adapter_code VARCHAR(50)
- operation_type VARCHAR(50)
- target_resource TEXT
- expected_current_state JSONB
- proposed_state JSONB
- risk_level VARCHAR(10)
- verification_requirements JSONB
- recovery_requirements JSONB

### Table 32: approvals

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- remediation_plan_id UUID FK remediation_plans.id
- approved_plan_hash TEXT
- requested_by UUID FK users.id
- approver_user_id UUID FK users.id NULL
- approval_scope JSONB
- approval_status VARCHAR(30)
- decision_reason TEXT NULL
- requested_at TIMESTAMPTZ
- decided_at TIMESTAMPTZ NULL
- expires_at TIMESTAMPTZ
- revoked_at TIMESTAMPTZ NULL
- consumed_at TIMESTAMPTZ NULL

Approval statuses:

- PENDING
- APPROVED
- REJECTED
- EXPIRED
- REVOKED
- INVALIDATED
- CONSUMED

Multiple approval records may be required
for high-risk independent review.

### Table 33: backup_records

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- remediation_plan_id UUID FK remediation_plans.id
- website_id UUID FK websites.id
- backup_type VARCHAR(50)
- resource_scope JSONB
- storage_reference TEXT
- integrity_hash TEXT
- backup_status VARCHAR(30)
- recovery_validation_status VARCHAR(30)
- created_at TIMESTAMPTZ
- verified_at TIMESTAMPTZ NULL
- retention_until TIMESTAMPTZ NULL

### Table 34: modification_executions

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- execution_id UUID FK agent_executions.id
- remediation_step_id UUID FK remediation_steps.id
- operation_key TEXT UNIQUE
- approval_reference UUID FK approvals.id
- backup_reference UUID FK backup_records.id
- before_state JSONB
- expected_after_state JSONB
- observed_after_state JSONB NULL
- modification_status VARCHAR(30)
- reconciliation_status VARCHAR(30)
- started_at TIMESTAMPTZ
- completed_at TIMESTAMPTZ NULL

The complete applicable approval set
shall be validated before modification.

### Table 35: verification_results

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- modification_execution_id UUID FK modification_executions.id
- criterion_code VARCHAR(50)
- expected_result JSONB
- actual_result JSONB
- evidence_references JSONB
- verification_status VARCHAR(30)
- verified_at TIMESTAMPTZ

### Table 36: regression_results

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- modification_execution_id UUID FK modification_executions.id
- check_type VARCHAR(50)
- target_resource TEXT
- baseline_evidence_id UUID FK evidence_records.id
- current_evidence_id UUID FK evidence_records.id NULL
- comparison_result JSONB
- regression_status VARCHAR(30)
- checked_at TIMESTAMPTZ

### Table 37: recovery_executions

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- modification_execution_id UUID FK modification_executions.id
- backup_id UUID FK backup_records.id
- recovery_authorization_reference TEXT
- recovery_reason TEXT
- recovery_status VARCHAR(30)
- restored_state JSONB NULL
- verification_result JSONB NULL
- started_at TIMESTAMPTZ
- completed_at TIMESTAMPTZ NULL

Successful recovery shall not automatically
mark the original execution successful.

## 11. Database Domain 6: Agent Memory

### Table 38: memory_records

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- website_id UUID FK websites.id
- source_execution_id UUID FK agent_executions.id
- memory_type VARCHAR(50)
- memory_content JSONB
- evidence_references JSONB
- validation_status VARCHAR(30)
- relevance_metadata JSONB
- expires_at TIMESTAMPTZ NULL
- created_at TIMESTAMPTZ

Memory shall contain relevant verified
context rather than unrestricted model output.

### Table 39: historical_outcomes

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- website_id UUID FK websites.id
- source_execution_id UUID FK agent_executions.id
- issue_code VARCHAR(80)
- applied_solution JSONB
- baseline_metrics JSONB
- verified_metrics JSONB
- regression_summary JSONB
- outcome_status VARCHAR(30)
- evidence_references JSONB
- verified_at TIMESTAMPTZ

Historical outcomes shall be evaluated
for applicability before reuse.

## 12. Database Domain 7: Reporting and Monitoring

### Table 40: reports

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- website_id UUID FK websites.id
- execution_id UUID FK agent_executions.id
- report_type VARCHAR(50)
- report_version INTEGER
- report_summary JSONB
- storage_reference TEXT NULL
- report_status VARCHAR(30)
- generated_at TIMESTAMPTZ

### Table 41: monitoring_schedules

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- website_id UUID FK websites.id
- created_by UUID FK users.id
- delegated_scope JSONB
- schedule_expression TEXT
- timezone VARCHAR(100)
- monitoring_configuration JSONB
- schedule_status VARCHAR(30)
- next_run_at TIMESTAMPTZ NULL
- created_at TIMESTAMPTZ
- updated_at TIMESTAMPTZ

Scheduled monitoring shall revalidate
authorization before every execution.

### Table 42: monitoring_runs

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- schedule_id UUID FK monitoring_schedules.id
- execution_id UUID FK agent_executions.id NULL
- scheduled_at TIMESTAMPTZ
- comparison_summary JSONB
- monitoring_status VARCHAR(30)
- started_at TIMESTAMPTZ NULL
- completed_at TIMESTAMPTZ NULL

### Table 43: notifications

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- recipient_user_id UUID FK users.id
- execution_id UUID FK agent_executions.id NULL
- notification_type VARCHAR(50)
- title TEXT
- sanitized_message TEXT
- deduplication_key TEXT
- delivery_status VARCHAR(30)
- read_at TIMESTAMPTZ NULL
- created_at TIMESTAMPTZ

## 13. Database Domain 8: Governance and Operations

### Table 44: audit_events

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id NULL
- actor_reference TEXT
- event_type VARCHAR(60)
- resource_type VARCHAR(50)
- resource_reference TEXT
- action_type VARCHAR(50)
- authorization_result VARCHAR(30)
- sanitized_event_data JSONB
- correlation_id UUID
- created_at TIMESTAMPTZ

Audit events shall be protected against
unauthorized updates and deletion.

### Table 45: ai_usage_records

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id
- execution_id UUID FK agent_executions.id
- provider_name VARCHAR(100)
- model_name VARCHAR(150)
- prompt_version VARCHAR(30)
- input_tokens BIGINT NULL
- output_tokens BIGINT NULL
- estimated_cost NUMERIC(18,8) NULL
- actual_cost NUMERIC(18,8) NULL
- currency_code VARCHAR(3) NULL
- latency_ms INTEGER NULL
- usage_status VARCHAR(30)
- created_at TIMESTAMPTZ

Estimated costs shall remain distinct
from confirmed provider charges.

### Table 46: policy_versions

Columns:

- id UUID PRIMARY KEY
- policy_code VARCHAR(80)
- policy_version INTEGER
- policy_definition JSONB
- policy_hash TEXT
- policy_status VARCHAR(30)
- approved_by UUID FK users.id NULL
- effective_at TIMESTAMPTZ NULL
- created_at TIMESTAMPTZ

The agent shall not modify trusted policies.

### Table 47: skill_definitions

Columns:

- id UUID PRIMARY KEY
- skill_code VARCHAR(50)
- skill_version VARCHAR(30)
- skill_name VARCHAR(150)
- definition_metadata JSONB
- enabled_status BOOLEAN
- registered_at TIMESTAMPTZ

Unique constraint:

skill_code, skill_version.

### Table 48: tool_definitions

Columns:

- id UUID PRIMARY KEY
- tool_code VARCHAR(50)
- tool_version VARCHAR(30)
- tool_name VARCHAR(150)
- definition_metadata JSONB
- side_effect_class VARCHAR(10)
- enabled_status BOOLEAN
- registered_at TIMESTAMPTZ

Unique constraint:

tool_code, tool_version.

Executable implementations shall originate
from trusted application code.

Database metadata alone shall not authorize
arbitrary executable tool registration.

### Table 49: outbox_events

Columns:

- id UUID PRIMARY KEY
- project_id UUID FK projects.id NULL
- aggregate_type VARCHAR(50)
- aggregate_id UUID
- event_type VARCHAR(60)
- event_payload JSONB
- delivery_status VARCHAR(30)
- attempt_count INTEGER
- available_at TIMESTAMPTZ
- published_at TIMESTAMPTZ NULL
- created_at TIMESTAMPTZ

Outbox events shall be committed consistently
with their originating application transaction.

Consumers shall handle duplicate delivery.

### Table 50: worker_leases

Columns:

- id UUID PRIMARY KEY
- execution_id UUID FK agent_executions.id
- worker_reference TEXT
- lease_version BIGINT
- lease_expires_at TIMESTAMPTZ
- heartbeat_at TIMESTAMPTZ
- created_at TIMESTAMPTZ

Worker ownership shall use controlled lease
acquisition and stale-owner protection.

Lease expiration alone shall not establish
that an external modification is safe to retry.

## 14. Referential Integrity

All project-scoped relationships shall
validate consistent project ownership.

Required mechanisms:

- Foreign key constraints.
- Composite scoped foreign keys where needed.
- Unique constraints.
- Application-level authorization.
- Transactional relationship validation.

UUID identifiers alone do not provide
authorization or project isolation.

JSONB references shall be validated.

Security-critical relationships should use
relational associations where appropriate.

Additional association tables may be required
during physical schema design.

## 15. Database Indexing Strategy

Proposed indexes:

- users.email
- project_memberships(project_id, user_id)
- websites(project_id, normalized_origin)
- agent_executions(project_id, current_state)
- agent_executions(website_id, created_at)
- execution_plans(execution_id, plan_version)
- workflow_transitions(execution_id, state_version)
- execution_checkpoints(execution_id, checkpoint_version)
- crawl_pages(crawl_run_id, normalized_url)
- technical_findings(website_id, issue_code)
- technical_findings(project_id, priority)
- technical_findings(website_id, finding_fingerprint)
- evidence_records(execution_id, collected_at)
- performance_measurements(website_id, measured_at)
- approvals(project_id, approval_status, expires_at)
- monitoring_schedules(schedule_status, next_run_at)
- audit_events(project_id, created_at)
- ai_usage_records(execution_id, created_at)
- outbox_events(delivery_status, available_at)

Long URL indexing shall consider PostgreSQL
index size limitations and normalized URL hashes.

Final indexes shall be validated using
actual query patterns and execution plans.

## 16. Database Transaction Architecture

Transactional operations shall include:

- Execution creation.
- Execution state transition.
- Plan version creation.
- Approval decision recording.
- Budget reservation.
- Evidence and finding association.
- Modification operation reservation.
- Checkpoint persistence.
- Durable event creation.

Execution state and corresponding transition
events shall be committed consistently.

External HTTP or CMS operations shall not
remain inside long-running database transactions.

External side effects cannot be reversed
using an ordinary database transaction.

They require supported reconciliation
and authorized recovery mechanisms.

## 17. Data Isolation

Every project-scoped data access shall
validate the authenticated project context.

Controls:

- Project-scoped repositories.
- Website-level permission validation.
- Scoped foreign key relationships.
- Restricted database service accounts.
- Cross-project access tests.

PostgreSQL row-level security is a proposed
defense-in-depth control.

Its policies and connection-pool behavior
shall be validated before adoption.

AI providers shall not receive direct
database credentials or SQL execution access.

## 18. Data Storage Strategy

PostgreSQL shall store:

- Structured application records.
- Execution states.
- Findings.
- Evidence metadata.
- Approval records.
- Historical outcomes.
- Operational events.

Controlled evidence storage shall store:

- Screenshots.
- Large HTML evidence files.
- Lighthouse result files.
- Generated reports.
- Authorized backup artifacts.

Initial evidence storage:

Local controlled filesystem.

Future evidence storage:

Access-controlled object storage.

Storage references shall be generated
and resolved by trusted backend components.

## 19. Data Security

Required controls:

- Least-privilege database credentials.
- Parameterized database queries.
- Secure database connections.
- Password hashing.
- Secret reference management.
- Sensitive field redaction.
- Access-controlled evidence retrieval.
- Restricted backup access.
- Audit event protection.

Secrets shall not appear in:

- Agent prompts.
- Execution checkpoints.
- Tool arguments stored in logs.
- Generated reports.
- Historical memory records.

## 20. Retention and Deletion

Retention policies shall be configurable.

Data categories:

- Temporary crawl observations.
- Evidence artifacts.
- Execution history.
- Reports.
- Audit events.
- Backup artifacts.
- Agent memory.

Deletion shall consider:

- Project ownership.
- Applicable retention requirements.
- Evidence dependencies.
- Pending recovery requirements.
- Audit preservation requirements.
- Authorized deletion requests.

Final retention durations require
stakeholder and security review.

## 21. Backup and Recovery

Database backups and website backups
are separate responsibilities.

Database recovery shall support:

- Scheduled database backups.
- Protected backup storage.
- Backup integrity verification.
- Tested restoration procedures.
- Defined recovery objectives.

Website backup records shall describe
supported website resource recovery.

A database backup does not automatically
provide recovery of external website changes.

Recovery time and recovery point objectives
shall be finalized before production deployment.

## 22. Migration Strategy

Use Alembic for versioned schema migrations.

Required practices:

- Review generated migration scripts.
- Test migrations against the test database.
- Preserve existing data.
- Validate constraints.
- Validate indexes.
- Review destructive changes.
- Maintain compatible deployment procedures.
- Test recovery from failed migrations.

Automatic destructive schema synchronization
shall not be enabled in production.

## 23. Proposed Folder Structure

backend/app/domain/
    identity.py
    website.py
    execution.py
    finding.py
    evidence.py
    remediation.py

backend/app/models/
    user.py
    project.py
    website.py
    execution.py
    crawl.py
    finding.py
    evidence.py
    approval.py
    remediation.py
    monitoring.py
    audit.py

backend/app/repositories/
    user_repository.py
    project_repository.py
    website_repository.py
    execution_repository.py
    finding_repository.py
    evidence_repository.py
    approval_repository.py

backend/app/infrastructure/database/
    base.py
    engine.py
    session.py
    transaction.py

backend/migrations/

These files shall be created incrementally
during application implementation.

## 24. Database Implementation Phases

Phase 1: Read-Only Foundation

- Identity and project management.
- Website registration and authorization.
- Agent execution records.
- Basic plans and workflow events.
- Crawl runs and page observations.
- Findings and evidence.
- Basic reports.
- Mandatory audit and budget controls.

Phase 2: Agent Intelligence

- Advanced execution plans.
- Diagnostic hypotheses.
- Agent decisions.
- Performance measurements.
- AI usage records.
- Advanced checkpoints.
- Versioned capability metadata.

Phase 3: Controlled Remediation

- Remediation plans and steps.
- Approvals.
- Backup records.
- Modification executions.
- Verification results.
- Regression results.
- Recovery executions.

Phase 4: Continuous Operations

- Historical memory.
- Historical outcomes.
- Monitoring schedules.
- Monitoring runs.
- Notifications.
- Advanced operational infrastructure.

Reliable dispatch and worker ownership
tables shall be introduced before any
execution capability that depends on them.

## 25. Database Testing Requirements

DB-001: Validate user uniqueness.
DB-002: Validate project membership.
DB-003: Reject cross-project relationships.
DB-004: Validate website authorization records.
DB-005: Create valid execution record.
DB-006: Reject invalid execution state.
DB-007: Validate plan version uniqueness.
DB-008: Persist workflow transition atomically.
DB-009: Restore execution checkpoint.
DB-010: Reject conflicting execution update.
DB-011: Prevent concurrent budget overspending.
DB-012: Persist crawl observations.
DB-013: Associate finding with evidence.
DB-014: Reject cross-project evidence association.
DB-015: Preserve unavailable performance metrics.
DB-016: Preserve lab and field metric distinction.
DB-017: Reject invalid approval references.
DB-018: Prevent mutation of approved plan version.
DB-019: Record backup integrity information.
DB-020: Reject duplicate modification operation.
DB-021: Preserve uncertain modification state.
DB-022: Persist verification results.
DB-023: Persist recovery outcomes.
DB-024: Prevent unauthorized memory retrieval.
DB-025: Prevent duplicate monitoring delivery.
DB-026: Protect audit records.
DB-027: Validate AI cost precision.
DB-028: Test database migration.
DB-029: Test database restoration.
DB-030: Test retention and deletion behavior.
DB-031: Prevent credential leakage.
DB-032: Validate duplicate outbox event handling.
DB-033: Reject stale worker ownership.
DB-034: Verify transaction rollback.
DB-035: Verify project-scoped repository access.

## 26. Pending Physical Schema Decisions

- Exact PostgreSQL version.
- Global administrative role assignments.
- Service identity persistence.
- Final scoped foreign key definitions.
- Additional association tables.
- Required column nullability.
- Check constraints and enum definitions.
- Evidence retention durations.
- Database backup schedule.
- Row-level security adoption.
- Production connection pooling.
- Worker lease implementation.
- Database migration deployment strategy.

These decisions shall be resolved before
enabling dependent application capabilities.

## 27. Approval Status

Draft - Pending architecture review.

This document proposes 50 logical tables.

It is not an executable SQL migration.

No PostgreSQL database, database table,
ORM model or migration is established
merely by creating this document.

Physical schema design shall be finalized
and tested incrementally during development.

