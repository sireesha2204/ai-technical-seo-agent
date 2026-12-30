from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from app.core.security.approval_policy import (
    ApprovalPolicy,
    ApprovalRecord,
    ApprovalStatus,
    ApprovalTarget,
    TargetEnvironment,
)
from app.core.security.models import PolicyOutcome

NOW = datetime(2026, 12, 30, 10, 0, tzinfo=UTC)

AUTHORIZED_APPROVERS = frozenset({"admin-001"})


@pytest.fixture
def target() -> ApprovalTarget:
    return ApprovalTarget(
        project_id="project-001",
        website_id="website-001",
        plan_id="plan-001",
        plan_version=1,
        plan_digest="test-plan-digest",
        environment=TargetEnvironment.STAGING,
    )


@pytest.fixture
def approval(
    target: ApprovalTarget,
) -> ApprovalRecord:
    return ApprovalRecord(
        approval_id="approval-001",
        target=target,
        requester_id="seo-001",
        approver_id="admin-001",
        status=ApprovalStatus.APPROVED,
        approved_at=NOW - timedelta(minutes=5),
        expires_at=NOW + timedelta(hours=1),
    )


def test_valid_approval(
    approval: ApprovalRecord,
    target: ApprovalTarget,
) -> None:
    decision = ApprovalPolicy().evaluate(approval, target, AUTHORIZED_APPROVERS, NOW)

    assert decision.allowed
    assert decision.code == "APPROVAL_VALID"


def test_missing_approval(
    target: ApprovalTarget,
) -> None:
    decision = ApprovalPolicy().evaluate(None, target, AUTHORIZED_APPROVERS, NOW)

    assert decision.outcome == PolicyOutcome.REQUIRE_APPROVAL


def test_pending_approval(
    approval: ApprovalRecord,
    target: ApprovalTarget,
) -> None:
    pending = replace(approval, status=ApprovalStatus.PENDING)

    decision = ApprovalPolicy().evaluate(pending, target, AUTHORIZED_APPROVERS, NOW)

    assert decision.code == "APPROVAL_PENDING"
    assert not decision.allowed


@pytest.mark.parametrize(
    "status",
    [
        ApprovalStatus.REJECTED,
        ApprovalStatus.EXPIRED,
        ApprovalStatus.REVOKED,
        ApprovalStatus.INVALIDATED,
        ApprovalStatus.CONSUMED,
    ],
)
def test_inactive_approval_blocked(
    approval: ApprovalRecord,
    target: ApprovalTarget,
    status: ApprovalStatus,
) -> None:
    inactive = replace(approval, status=status)

    decision = ApprovalPolicy().evaluate(inactive, target, AUTHORIZED_APPROVERS, NOW)

    assert not decision.allowed


def test_expired_approval(
    approval: ApprovalRecord,
    target: ApprovalTarget,
) -> None:
    expired = replace(approval, expires_at=NOW)

    decision = ApprovalPolicy().evaluate(expired, target, AUTHORIZED_APPROVERS, NOW)

    assert decision.code == "APPROVAL_EXPIRED"


def test_unauthorized_approver(
    approval: ApprovalRecord,
    target: ApprovalTarget,
) -> None:
    decision = ApprovalPolicy().evaluate(approval, target, frozenset(), NOW)

    assert decision.code == "UNAUTHORIZED_APPROVER"


def test_self_approval_blocked(
    approval: ApprovalRecord,
    target: ApprovalTarget,
) -> None:
    modified = replace(approval, requester_id="admin-001")

    decision = ApprovalPolicy().evaluate(modified, target, AUTHORIZED_APPROVERS, NOW)

    assert decision.code == "SELF_APPROVAL_BLOCKED"


@pytest.mark.parametrize(
    "changes",
    [
        {"project_id": "project-002"},
        {"website_id": "website-002"},
        {"plan_id": "plan-002"},
        {"plan_version": 2},
        {"plan_digest": "changed-digest"},
        {"environment": TargetEnvironment.PRODUCTION},
    ],
)
def test_changed_target_blocked(
    approval: ApprovalRecord,
    target: ApprovalTarget,
    changes: dict[str, object],
) -> None:
    changed = replace(target, **changes)

    decision = ApprovalPolicy().evaluate(approval, changed, AUTHORIZED_APPROVERS, NOW)

    assert decision.code == "APPROVAL_TARGET_MISMATCH"


def test_future_approval_blocked(
    approval: ApprovalRecord,
    target: ApprovalTarget,
) -> None:
    future = replace(
        approval,
        approved_at=NOW + timedelta(minutes=5),
    )

    decision = ApprovalPolicy().evaluate(future, target, AUTHORIZED_APPROVERS, NOW)

    assert decision.code == "INVALID_APPROVAL_TIME"


def test_naive_timestamp_blocked(
    approval: ApprovalRecord,
    target: ApprovalTarget,
) -> None:
    invalid = replace(
        approval,
        approved_at=NOW.replace(tzinfo=None),
    )

    decision = ApprovalPolicy().evaluate(invalid, target, AUTHORIZED_APPROVERS, NOW)

    assert decision.code == "INVALID_APPROVAL_TIME"


def test_invalid_expiry_blocked(
    approval: ApprovalRecord,
    target: ApprovalTarget,
) -> None:
    invalid = replace(
        approval,
        expires_at=approval.approved_at,
    )

    decision = ApprovalPolicy().evaluate(invalid, target, AUTHORIZED_APPROVERS, NOW)

    assert decision.code == "INVALID_APPROVAL_TIME"


def test_missing_approval_id(
    approval: ApprovalRecord,
    target: ApprovalTarget,
) -> None:
    invalid = replace(approval, approval_id="")

    decision = ApprovalPolicy().evaluate(invalid, target, AUTHORIZED_APPROVERS, NOW)

    assert decision.code == "INVALID_APPROVAL_RECORD"
