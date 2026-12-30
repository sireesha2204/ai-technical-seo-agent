from dataclasses import replace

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
def engine() -> GuardrailsEngine:
    return GuardrailsEngine(
        policy_engine=PolicyEngine(AppSettings(_env_file=None)),
        network_policy=NetworkPolicy(resolver=lambda host, port: ("8.8.8.8",)),
        budget_manager=BudgetManager(BudgetLimits()),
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


def test_valid_network_preflight(
    engine: GuardrailsEngine,
    context: PolicyContext,
    scope: WebsiteScope,
) -> None:
    decision = engine.evaluate_network_request(
        context,
        "https://renewlium.com",
        scope,
    )

    assert decision.allowed
    assert decision.code == "NETWORK_PREFLIGHT_PASSED"
    assert decision.network is not None


def test_unauthenticated_user_blocked(
    engine: GuardrailsEngine,
    context: PolicyContext,
    scope: WebsiteScope,
) -> None:
    decision = engine.evaluate_network_request(
        replace(context, authenticated=False),
        "https://renewlium.com",
        scope,
    )

    assert not decision.allowed
    assert decision.code == "AUTHENTICATION_REQUIRED"


def test_unauthorized_project_blocked(
    engine: GuardrailsEngine,
    context: PolicyContext,
) -> None:
    decision = engine.evaluate_operation(replace(context, project_access=False))

    assert decision.code == "PROJECT_ACCESS_DENIED"


def test_modification_blocked(
    engine: GuardrailsEngine,
    context: PolicyContext,
) -> None:
    decision = engine.evaluate_operation(
        replace(
            context,
            operation=OperationType.MODIFY,
        )
    )

    assert decision.code == "MODIFICATION_DISABLED"


def test_external_website_blocked(
    engine: GuardrailsEngine,
    context: PolicyContext,
    scope: WebsiteScope,
) -> None:
    decision = engine.evaluate_network_request(
        context,
        "https://example.com",
        scope,
    )

    assert decision.code == "OUTSIDE_WEBSITE_SCOPE"


def test_invalid_url_blocked(
    engine: GuardrailsEngine,
    context: PolicyContext,
    scope: WebsiteScope,
) -> None:
    decision = engine.evaluate_network_request(
        context,
        "http://localhost",
        scope,
    )

    assert decision.code == "INVALID_URL"


def test_private_network_blocked(
    engine: GuardrailsEngine,
    context: PolicyContext,
    scope: WebsiteScope,
) -> None:
    engine.network_policy = NetworkPolicy(resolver=lambda host, port: ("127.0.0.1",))

    decision = engine.evaluate_network_request(
        context,
        "https://renewlium.com",
        scope,
    )

    assert decision.code == "NETWORK_SECURITY_BLOCKED"


def test_excessive_depth_blocked(
    engine: GuardrailsEngine,
    context: PolicyContext,
    scope: WebsiteScope,
) -> None:
    decision = engine.evaluate_network_request(
        context,
        "https://renewlium.com",
        scope,
        depth=4,
    )

    assert decision.code == "EXECUTION_BUDGET_EXCEEDED"


def test_negative_depth_blocked(
    engine: GuardrailsEngine,
    context: PolicyContext,
    scope: WebsiteScope,
) -> None:
    decision = engine.evaluate_network_request(
        context,
        "https://renewlium.com",
        scope,
        depth=-1,
    )

    assert decision.code == "INVALID_CRAWL_DEPTH"


@pytest.mark.parametrize(
    ("resource", "expected_code"),
    [
        (
            BudgetResource.NETWORK_REQUESTS,
            "NETWORK_BUDGET_EXHAUSTED",
        ),
        (
            BudgetResource.TOOL_CALLS,
            "TOOL_BUDGET_EXHAUSTED",
        ),
    ],
)
def test_exhausted_budget_blocked(
    engine: GuardrailsEngine,
    context: PolicyContext,
    scope: WebsiteScope,
    resource: BudgetResource,
    expected_code: str,
) -> None:
    remaining = engine.budget_manager.remaining(resource)

    engine.budget_manager.consume(
        resource,
        remaining,
    )

    decision = engine.evaluate_network_request(
        context,
        "https://renewlium.com",
        scope,
    )

    assert decision.code == expected_code


def test_analysis_cannot_fetch_network(
    engine: GuardrailsEngine,
    context: PolicyContext,
    scope: WebsiteScope,
) -> None:
    decision = engine.evaluate_network_request(
        replace(
            context,
            operation=OperationType.ANALYZE,
        ),
        "https://renewlium.com",
        scope,
    )

    assert decision.code == "NETWORK_OPERATION_DENIED"


def test_denied_request_does_not_resolve_dns(
    engine: GuardrailsEngine,
    context: PolicyContext,
    scope: WebsiteScope,
) -> None:
    def forbidden_resolver(
        host: str,
        port: int,
    ) -> tuple[str, ...]:
        pytest.fail("Denied request must not resolve DNS.")

    engine.network_policy = NetworkPolicy(resolver=forbidden_resolver)

    decision = engine.evaluate_network_request(
        context,
        "https://example.com",
        scope,
    )

    assert not decision.allowed


def test_execution_timeout_blocked(
    engine: GuardrailsEngine,
    context: PolicyContext,
) -> None:
    current_time = [0.0]

    engine.budget_manager = BudgetManager(
        BudgetLimits(max_execution_seconds=10),
        clock=lambda: current_time[0],
    )

    current_time[0] = 10.0

    decision = engine.evaluate_operation(context)

    assert decision.code == "EXECUTION_TIMEOUT"
