from dataclasses import dataclass

from app.core.config import AppSettings
from app.core.security.models import (
    OperationType,
    PolicyDecision,
    PolicyOutcome,
    RiskLevel,
    UserRole,
)


@dataclass(frozen=True, slots=True)
class PolicyContext:
    role: UserRole
    operation: OperationType
    risk: RiskLevel
    authenticated: bool = False
    project_access: bool = False
    website_authorized: bool = False


ROLE_PERMISSIONS: dict[UserRole, frozenset[OperationType]] = {
    UserRole.SYSTEM_ADMIN: frozenset(
        {
            OperationType.READ,
        }
    ),
    UserRole.SEO_ENGINEER: frozenset(
        {
            OperationType.READ,
            OperationType.ANALYZE,
            OperationType.RECOMMEND,
        }
    ),
    UserRole.WEBSITE_ADMIN: frozenset(
        {
            OperationType.READ,
            OperationType.ANALYZE,
            OperationType.RECOMMEND,
        }
    ),
    UserRole.MANAGER: frozenset(
        {
            OperationType.READ,
            OperationType.ANALYZE,
        }
    ),
    UserRole.VIEWER: frozenset(
        {
            OperationType.READ,
        }
    ),
}


class PolicyEngine:
    """Evaluate operations against release safety policies."""

    def __init__(self, settings: AppSettings) -> None:
        self.settings = settings

    @staticmethod
    def deny(code: str, reason: str) -> PolicyDecision:
        return PolicyDecision(
            outcome=PolicyOutcome.DENY,
            code=code,
            reason=reason,
        )

    def evaluate(self, context: PolicyContext) -> PolicyDecision:
        if not context.authenticated:
            return self.deny(
                "AUTHENTICATION_REQUIRED",
                "Authentication is required.",
            )

        if not context.project_access:
            return self.deny(
                "PROJECT_ACCESS_DENIED",
                "Project access is not authorized.",
            )

        if not context.website_authorized:
            return self.deny(
                "WEBSITE_NOT_AUTHORIZED",
                "Website access is not authorized.",
            )

        if context.risk == RiskLevel.R4:
            return self.deny(
                "PROHIBITED_RISK",
                "Prohibited operations are not allowed.",
            )

        if context.operation in (
            OperationType.MODIFY,
            OperationType.RECOVER,
        ):
            return self.deny(
                "MODIFICATION_DISABLED",
                "Website changes are disabled in this release.",
            )

        if self.settings.agent_execution_mode != "read_only":
            return self.deny(
                "INVALID_EXECUTION_MODE",
                "Execution mode is not supported.",
            )

        if context.risk != RiskLevel.R0:
            return self.deny(
                "RISK_NOT_SUPPORTED",
                "Only read-only operations are supported.",
            )

        permissions = ROLE_PERMISSIONS.get(
            context.role,
            frozenset(),
        )

        if context.operation not in permissions:
            return self.deny(
                "ROLE_PERMISSION_DENIED",
                "Role does not permit this operation.",
            )

        return PolicyDecision(
            outcome=PolicyOutcome.ALLOW,
            code="OPERATION_ALLOWED",
            reason="Operation satisfies current policy checks.",
        )
