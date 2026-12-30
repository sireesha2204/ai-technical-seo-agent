from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from app.agents.guardrails.budget_manager import (
    BudgetLimits,
    BudgetManager,
    BudgetResource,
)
from app.agents.guardrails.guardrails_engine import (
    GuardrailsEngine,
)
from app.core.config import AppSettings
from app.core.permissions.policy_engine import (
    PolicyContext,
    PolicyEngine,
)
from app.core.security.approval_policy import (
    ApprovalPolicy,
    ApprovalRecord,
    ApprovalStatus,
    ApprovalTarget,
    TargetEnvironment,
)
from app.core.security.models import (
    OperationType,
    RiskLevel,
    UserRole,
)
from app.core.security.network_policy import NetworkPolicy
from app.core.security.scope_validator import (
    ScopeValidator,
    WebsiteScope,
)


@pytest.fixture
def context() -> PolicyContext:
    return PolicyContext(
        role=UserRole.SEO_ENGINEER,
        operation=OperationType.READ,
        risk=RiskLevel.R0,
        authenticated=True,
        project_access=True,
        website_authorized=True,
    )


@pytest.fixture
def scope() -> WebsiteScope:
    return ScopeValidator().create_scope("https://renewlium.com")


@pytest.fixture
def engine() -> GuardrailsEngine:
    return GuardrailsEngine(
        policy_engine=PolicyEngine(AppSettings(_env_file=None)),
        network_policy=NetworkPolicy(resolver=lambda host, port: ("8.8.8.8",)),
        budget_manager=BudgetManager(BudgetLimits()),
    )


@pytest.mark.security
def test_authorized_read_preflight(
    engine: GuardrailsEngine,
    context: PolicyContext,
    scope: WebsiteScope,
) -> None:
    decision = engine.evaluate_network_request(
        context,
        "https://renewlium.com/about",
        scope,
    )

    assert decision.allowed
    assert decision.network is not None


@pytest.mark.security
@pytest.mark.parametrize(
    "role",
    list(UserRole),
)
@pytest.mark.parametrize(
    "operation",
    [
        OperationType.MODIFY,
        OperationType.RECOVER,
    ],
)
def test_all_roles_cannot_modify_website(
    engine: GuardrailsEngine,
    context: PolicyContext,
    role: UserRole,
    operation: OperationType,
) -> None:
    decision = engine.evaluate_operation(
        replace(
            context,
            role=role,
            operation=operation,
        )
    )

    assert not decision.allowed
    assert decision.code == "MODIFICATION_DISABLED"


@pytest.mark.security
@pytest.mark.parametrize(
    "url",
    [
        "https://example.com",
        "https://renewlium.com.example.com",
        "https://blog.renewlium.com",
        "http://localhost",
        "http://127.0.0.1",
        "http://169.254.169.254",
    ],
)
def test_unsafe_targets_never_reach_dns(
    engine: GuardrailsEngine,
    context: PolicyContext,
    scope: WebsiteScope,
    url: str,
) -> None:
    def forbidden_resolver(
        host: str,
        port: int,
    ) -> tuple[str, ...]:
        pytest.fail("Unsafe destination reached DNS resolution.")

    engine.network_policy = NetworkPolicy(resolver=forbidden_resolver)

    decision = engine.evaluate_network_request(
        context,
        url,
        scope,
    )

    assert not decision.allowed


@pytest.mark.security
@pytest.mark.parametrize(
    "field",
    [
        "authenticated",
        "project_access",
        "website_authorized",
    ],
)
def test_missing_permission_never_reaches_dns(
    engine: GuardrailsEngine,
    context: PolicyContext,
    scope: WebsiteScope,
    field: str,
) -> None:
    def forbidden_resolver(
        host: str,
        port: int,
    ) -> tuple[str, ...]:
        pytest.fail("Unauthorized request reached DNS resolution.")

    engine.network_policy = NetworkPolicy(resolver=forbidden_resolver)

    decision = engine.evaluate_network_request(
        replace(context, **{field: False}),
        "https://renewlium.com",
        scope,
    )

    assert not decision.allowed


@pytest.mark.security
def test_valid_approval_cannot_override_read_only(
    engine: GuardrailsEngine,
    context: PolicyContext,
) -> None:
    now = datetime.now(UTC)

    target = ApprovalTarget(
        project_id="project-001",
        website_id="website-001",
        plan_id="plan-001",
        plan_version=1,
        plan_digest="test-digest",
        environment=TargetEnvironment.STAGING,
    )

    approval = ApprovalRecord(
        approval_id="approval-001",
        target=target,
        requester_id="seo-001",
        approver_id="admin-001",
        status=ApprovalStatus.APPROVED,
        approved_at=now - timedelta(minutes=1),
        expires_at=now + timedelta(hours=1),
    )

    approval_decision = ApprovalPolicy().evaluate(
        approval,
        target,
        frozenset({"admin-001"}),
        now,
    )

    assert approval_decision.allowed

    operation_decision = engine.evaluate_operation(
        replace(
            context,
            operation=OperationType.MODIFY,
        )
    )

    assert not operation_decision.allowed
    assert operation_decision.code == "MODIFICATION_DISABLED"


@pytest.mark.security
def test_mixed_dns_results_block_execution(
    engine: GuardrailsEngine,
    context: PolicyContext,
    scope: WebsiteScope,
) -> None:
    engine.network_policy = NetworkPolicy(
        resolver=lambda host, port: (
            "8.8.8.8",
            "192.168.1.1",
        )
    )

    decision = engine.evaluate_network_request(
        context,
        "https://renewlium.com",
        scope,
    )

    assert not decision.allowed
    assert decision.code == "NETWORK_SECURITY_BLOCKED"


@pytest.mark.security
def test_exhausted_budget_never_reaches_dns(
    engine: GuardrailsEngine,
    context: PolicyContext,
    scope: WebsiteScope,
) -> None:
    remaining = engine.budget_manager.remaining(BudgetResource.NETWORK_REQUESTS)

    engine.budget_manager.consume(
        BudgetResource.NETWORK_REQUESTS,
        remaining,
    )

    def forbidden_resolver(
        host: str,
        port: int,
    ) -> tuple[str, ...]:
        pytest.fail("Exhausted execution reached DNS resolution.")

    engine.network_policy = NetworkPolicy(resolver=forbidden_resolver)

    decision = engine.evaluate_network_request(
        context,
        "https://renewlium.com",
        scope,
    )

    assert not decision.allowed
    assert decision.code == "NETWORK_BUDGET_EXHAUSTED"
