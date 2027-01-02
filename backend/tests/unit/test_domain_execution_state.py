"""Verify canonical execution state ownership."""

import pytest

from app.domain.execution_state import ExecutionState
from app.models.execution import ExecutionState as ModelExecutionState

pytestmark = pytest.mark.unit


def test_canonical_execution_states() -> None:
    assert tuple(state.value for state in ExecutionState) == (
        "CREATED",
        "VALIDATING",
        "PLANNING",
        "RUNNING",
        "INVESTIGATING",
        "AWAITING_USER_INPUT",
        "AWAITING_APPROVAL",
        "PREPARING_MODIFICATION",
        "MODIFYING",
        "VERIFYING",
        "RECOVERING",
        "REPORTING",
        "COMPLETED",
        "PARTIALLY_COMPLETED",
        "BLOCKED",
        "FAILED",
        "CANCELLED",
        "ESCALATED",
    )


def test_model_execution_state_compatibility() -> None:
    assert ModelExecutionState is ExecutionState
