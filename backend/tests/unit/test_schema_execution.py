"""Verify read-only execution API contracts."""

from uuid import UUID, uuid4

import pytest
from pydantic import ValidationError

from app.domain.execution_state import ExecutionState as State
from app.schemas.execution import (
    ExecutionPath,
    ExecutionSnapshotResponse,
)

pytestmark = pytest.mark.unit


def path_data() -> dict[str, object]:
    return {
        "project_id": uuid4(),
        "website_id": uuid4(),
        "execution_id": uuid4(),
    }


def response_data() -> dict[str, object]:
    return {
        **path_data(),
        "current_state": State.RUNNING,
        "state_version": 1,
        "execution_mode": "read_only",
    }


def test_valid_execution_path() -> None:
    data = path_data()
    result = ExecutionPath.model_validate(data)

    assert result.execution_id == data["execution_id"]


@pytest.mark.parametrize(
    "field",
    ["project_id", "website_id", "execution_id"],
)
def test_invalid_scope_identifier(field: str) -> None:
    data = path_data()
    data[field] = UUID(int=0)

    with pytest.raises(ValidationError):
        ExecutionPath.model_validate(data)


@pytest.mark.parametrize(
    "field",
    [
        "actor_user_id",
        "target_state",
        "triggering_event",
        "policy_allows_progress",
        "authorization_current",
    ],
)
def test_untrusted_workflow_controls(field: str) -> None:
    data = path_data()
    data[field] = True

    with pytest.raises(ValidationError):
        ExecutionPath.model_validate(data)


def test_running_execution_response() -> None:
    result = ExecutionSnapshotResponse.model_validate(response_data())

    assert result.current_state is State.RUNNING
    assert result.is_terminal is False
    assert result.model_dump(mode="json")["current_state"] == "RUNNING"


def test_terminal_execution_response() -> None:
    data = response_data()
    data["current_state"] = State.COMPLETED

    result = ExecutionSnapshotResponse.model_validate(data)

    assert result.is_terminal is True


@pytest.mark.parametrize(
    "state",
    [
        State.AWAITING_APPROVAL,
        State.PREPARING_MODIFICATION,
        State.MODIFYING,
        State.RECOVERING,
    ],
)
def test_unsupported_read_only_state(state: State) -> None:
    data = response_data()
    data["current_state"] = state

    with pytest.raises(ValidationError):
        ExecutionSnapshotResponse.model_validate(data)


@pytest.mark.parametrize(
    "version",
    [0, -1, True, 2_147_483_648],
)
def test_invalid_state_version(version: object) -> None:
    data = response_data()
    data["state_version"] = version

    with pytest.raises(ValidationError):
        ExecutionSnapshotResponse.model_validate(data)


@pytest.mark.parametrize(
    "field",
    [
        "is_terminal",
        "private_reasoning",
        "internal_policy_result",
    ],
)
def test_unexpected_response_fields(field: str) -> None:
    data = response_data()
    data[field] = True

    with pytest.raises(ValidationError):
        ExecutionSnapshotResponse.model_validate(data)


def test_unsupported_execution_mode() -> None:
    data = response_data()
    data["execution_mode"] = "modify"

    with pytest.raises(ValidationError):
        ExecutionSnapshotResponse.model_validate(data)


def test_unknown_execution_state() -> None:
    data = response_data()
    data["current_state"] = "UNKNOWN"

    with pytest.raises(ValidationError):
        ExecutionSnapshotResponse.model_validate(data)
