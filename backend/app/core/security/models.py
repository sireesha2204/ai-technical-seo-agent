from dataclasses import dataclass
from enum import StrEnum


class UserRole(StrEnum):
    SYSTEM_ADMIN = "system_admin"
    SEO_ENGINEER = "seo_engineer"
    WEBSITE_ADMIN = "website_admin"
    MANAGER = "manager"
    VIEWER = "viewer"


class OperationType(StrEnum):
    READ = "read"
    ANALYZE = "analyze"
    RECOMMEND = "recommend"
    MODIFY = "modify"
    RECOVER = "recover"


class RiskLevel(StrEnum):
    R0 = "read_only"
    R1 = "low"
    R2 = "medium"
    R3 = "high"
    R4 = "prohibited"


class PolicyOutcome(StrEnum):
    ALLOW = "allow"
    DENY = "deny"
    REQUIRE_APPROVAL = "require_approval"


@dataclass(frozen=True, slots=True)
class PolicyDecision:
    outcome: PolicyOutcome
    code: str
    reason: str

    @property
    def allowed(self) -> bool:
        return self.outcome == PolicyOutcome.ALLOW
