from dataclasses import dataclass

from app.agents.guardrails.budget_manager import (
    BudgetExceededError,
    BudgetManager,
    BudgetResource,
)
from app.core.permissions.policy_engine import (
    PolicyContext,
    PolicyEngine,
)
from app.core.security.models import OperationType
from app.core.security.network_policy import (
    NetworkDecision,
    NetworkPolicy,
    NetworkSecurityError,
)
from app.core.security.scope_validator import (
    ScopeValidator,
    WebsiteScope,
)
from app.core.security.url_validator import (
    URLValidationError,
)


@dataclass(frozen=True, slots=True)
class GuardrailDecision:
    allowed: bool
    code: str
    reason: str
    network: NetworkDecision | None = None


class GuardrailsEngine:
    """Coordinate preliminary read-only safety checks."""

    def __init__(
        self,
        policy_engine: PolicyEngine,
        network_policy: NetworkPolicy,
        budget_manager: BudgetManager,
    ) -> None:
        self.policy_engine = policy_engine
        self.network_policy = network_policy
        self.budget_manager = budget_manager
        self.scope_validator = ScopeValidator()

    @staticmethod
    def deny(
        code: str,
        reason: str,
    ) -> GuardrailDecision:
        return GuardrailDecision(
            allowed=False,
            code=code,
            reason=reason,
        )

    def evaluate_operation(
        self,
        context: PolicyContext,
    ) -> GuardrailDecision:
        policy = self.policy_engine.evaluate(context)

        if not policy.allowed:
            return self.deny(
                policy.code,
                policy.reason,
            )

        try:
            self.budget_manager.check_time()
        except BudgetExceededError:
            return self.deny(
                "EXECUTION_TIMEOUT",
                "Execution time limit exceeded.",
            )

        return GuardrailDecision(
            allowed=True,
            code="OPERATION_CHECKS_PASSED",
            reason="Preliminary operation checks passed.",
        )

    def evaluate_network_request(
        self,
        context: PolicyContext,
        url: str,
        scope: WebsiteScope,
        depth: int = 0,
    ) -> GuardrailDecision:
        operation = self.evaluate_operation(context)

        if not operation.allowed:
            return operation

        if context.operation != OperationType.READ:
            return self.deny(
                "NETWORK_OPERATION_DENIED",
                "Network requests require a read operation.",
            )

        scope_decision = self.scope_validator.validate(
            url,
            scope,
        )

        if not scope_decision.allowed:
            return self.deny(
                scope_decision.code,
                scope_decision.reason,
            )

        try:
            self.budget_manager.check_depth(depth)

            if self.budget_manager.remaining(BudgetResource.NETWORK_REQUESTS) <= 0:
                return self.deny(
                    "NETWORK_BUDGET_EXHAUSTED",
                    "Network request budget is exhausted.",
                )

            if self.budget_manager.remaining(BudgetResource.TOOL_CALLS) <= 0:
                return self.deny(
                    "TOOL_BUDGET_EXHAUSTED",
                    "Tool call budget is exhausted.",
                )

        except BudgetExceededError:
            return self.deny(
                "EXECUTION_BUDGET_EXCEEDED",
                "Execution budget limit exceeded.",
            )
        except ValueError:
            return self.deny(
                "INVALID_CRAWL_DEPTH",
                "Crawl depth is invalid.",
            )

        try:
            network = self.network_policy.validate_destination(url)

            self.budget_manager.check_time()

        except (NetworkSecurityError, URLValidationError):
            return self.deny(
                "NETWORK_SECURITY_BLOCKED",
                "Network destination failed security checks.",
            )
        except BudgetExceededError:
            return self.deny(
                "EXECUTION_TIMEOUT",
                "Execution time limit exceeded.",
            )

        return GuardrailDecision(
            allowed=True,
            code="NETWORK_PREFLIGHT_PASSED",
            reason="Preliminary network checks passed.",
            network=network,
        )
