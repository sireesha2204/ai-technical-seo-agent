from dataclasses import replace

import pytest

from app.core.config import AppSettings
from app.core.permissions.policy_engine import (
    PolicyContext,
    PolicyEngine,
)
from app.core.security.models import (
    OperationType,
    PolicyOutcome,
    RiskLevel,
    UserRole,
)


@pytest.fixture
def engine() -> PolicyEngine:
    return PolicyEngine(AppSettings(_env_file=None))


@pytest.fixture
def context() -> PolicyContext:
    return PolicyContext(
        role=UserRole.SEO_ENGINEER,
        operation=OperationType.ANALYZE,
        risk=RiskLevel.R0,
        authenticated=True,
        project_access=True,
        website_authorized=True,
    )


def test_authorized_analysis(
    engine: PolicyEngine,
    context: PolicyContext,
) -> None:
    decision = engine.evaluate(context)

    assert decision.allowed
    assert decision.outcome == PolicyOutcome.ALLOW


def test_unauthenticated_user(
    engine: PolicyEngine,
    context: PolicyContext,
) -> None:
    decision = engine.evaluate(replace(context, authenticated=False))

    assert not decision.allowed
    assert decision.code == "AUTHENTICATION_REQUIRED"


def test_unauthorized_project(
    engine: PolicyEngine,
    context: PolicyContext,
) -> None:
    decision = engine.evaluate(replace(context, project_access=False))

    assert decision.code == "PROJECT_ACCESS_DENIED"


def test_unauthorized_website(
    engine: PolicyEngine,
    context: PolicyContext,
) -> None:
    decision = engine.evaluate(replace(context, website_authorized=False))

    assert decision.code == "WEBSITE_NOT_AUTHORIZED"


def test_prohibited_risk(
    engine: PolicyEngine,
    context: PolicyContext,
) -> None:
    decision = engine.evaluate(replace(context, risk=RiskLevel.R4))

    assert decision.code == "PROHIBITED_RISK"


@pytest.mark.parametrize(
    "operation",
    [OperationType.MODIFY, OperationType.RECOVER],
)
def test_website_changes_blocked(
    engine: PolicyEngine,
    context: PolicyContext,
    operation: OperationType,
) -> None:
    decision = engine.evaluate(replace(context, operation=operation))

    assert decision.code == "MODIFICATION_DISABLED"


def test_viewer_analysis_blocked(
    engine: PolicyEngine,
    context: PolicyContext,
) -> None:
    decision = engine.evaluate(replace(context, role=UserRole.VIEWER))

    assert decision.code == "ROLE_PERMISSION_DENIED"


def test_viewer_read_allowed(
    engine: PolicyEngine,
    context: PolicyContext,
) -> None:
    decision = engine.evaluate(
        replace(
            context,
            role=UserRole.VIEWER,
            operation=OperationType.READ,
        )
    )

    assert decision.allowed


def test_high_risk_blocked(
    engine: PolicyEngine,
    context: PolicyContext,
) -> None:
    decision = engine.evaluate(replace(context, risk=RiskLevel.R3))

    assert decision.code == "RISK_NOT_SUPPORTED"


def test_default_context_denied(
    engine: PolicyEngine,
) -> None:
    context = PolicyContext(
        role=UserRole.SEO_ENGINEER,
        operation=OperationType.READ,
        risk=RiskLevel.R0,
    )

    assert not engine.evaluate(context).allowed
