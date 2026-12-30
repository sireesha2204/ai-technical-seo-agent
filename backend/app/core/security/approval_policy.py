from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum

from app.core.security.models import (
    PolicyDecision,
    PolicyOutcome,
)


class ApprovalStatus(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"
    REVOKED = "revoked"
    INVALIDATED = "invalidated"
    CONSUMED = "consumed"


class TargetEnvironment(StrEnum):
    STAGING = "staging"
    PRODUCTION = "production"


@dataclass(frozen=True, slots=True)
class ApprovalTarget:
    project_id: str
    website_id: str
    plan_id: str
    plan_version: int
    plan_digest: str
    environment: TargetEnvironment


@dataclass(frozen=True, slots=True)
class ApprovalRecord:
    approval_id: str
    target: ApprovalTarget
    requester_id: str
    approver_id: str
    status: ApprovalStatus
    approved_at: datetime
    expires_at: datetime


class ApprovalPolicy:
    """Validate approval records without executing changes."""

    @staticmethod
    def deny(
        code: str,
        reason: str,
    ) -> PolicyDecision:
        return PolicyDecision(
            outcome=PolicyOutcome.DENY,
            code=code,
            reason=reason,
        )

    def evaluate(
        self,
        approval: ApprovalRecord | None,
        target: ApprovalTarget,
        authorized_approver_ids: frozenset[str],
        now: datetime | None = None,
    ) -> PolicyDecision:
        current_time = now if now is not None else datetime.now(UTC)

        if approval is None:
            return PolicyDecision(
                outcome=PolicyOutcome.REQUIRE_APPROVAL,
                code="APPROVAL_REQUIRED",
                reason="Human approval is required.",
            )

        if approval.status == ApprovalStatus.PENDING:
            return PolicyDecision(
                outcome=PolicyOutcome.REQUIRE_APPROVAL,
                code="APPROVAL_PENDING",
                reason="Approval is awaiting review.",
            )

        if approval.status != ApprovalStatus.APPROVED:
            return self.deny(
                "APPROVAL_NOT_ACTIVE",
                "Approval is not active.",
            )

        if any(
            value.utcoffset() is None
            for value in (
                current_time,
                approval.approved_at,
                approval.expires_at,
            )
        ):
            return self.deny(
                "INVALID_APPROVAL_TIME",
                "Timezone-aware timestamps are required.",
            )

        if approval.approved_at > current_time or approval.expires_at <= approval.approved_at:
            return self.deny(
                "INVALID_APPROVAL_TIME",
                "Approval timestamps are invalid.",
            )

        if current_time >= approval.expires_at:
            return self.deny(
                "APPROVAL_EXPIRED",
                "Approval validity period has ended.",
            )

        if not approval.approver_id or approval.approver_id not in authorized_approver_ids:
            return self.deny(
                "UNAUTHORIZED_APPROVER",
                "Approver does not have permission.",
            )

        if not approval.requester_id or approval.requester_id == approval.approver_id:
            return self.deny(
                "SELF_APPROVAL_BLOCKED",
                "Independent approval is required.",
            )

        if approval.target != target:
            return self.deny(
                "APPROVAL_TARGET_MISMATCH",
                "Approved plan or target has changed.",
            )

        if (
            not approval.approval_id
            or not target.project_id
            or not target.website_id
            or not target.plan_id
            or not target.plan_digest
            or target.plan_version < 1
        ):
            return self.deny(
                "INVALID_APPROVAL_RECORD",
                "Approval identifiers are incomplete.",
            )

        return PolicyDecision(
            outcome=PolicyOutcome.ALLOW,
            code="APPROVAL_VALID",
            reason="Approval validation passed.",
        )
