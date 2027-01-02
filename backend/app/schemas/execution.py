"""Read-only execution and workflow API contracts."""

from typing import Literal

from pydantic import computed_field, field_validator

from app.domain.execution_state import ExecutionState
from app.domain.workflow_categories import TERMINAL_STATES
from app.schemas.common import NonZeroUUID, PositiveVersion, ResponseSchema
from app.schemas.website import WebsitePath

UNSUPPORTED_READ_ONLY_STATES = frozenset(
    {
        ExecutionState.AWAITING_APPROVAL,
        ExecutionState.PREPARING_MODIFICATION,
        ExecutionState.MODIFYING,
        ExecutionState.RECOVERING,
    }
)


class ExecutionPath(WebsitePath):
    """Identify an execution within project and website scope."""

    execution_id: NonZeroUUID


class ExecutionSnapshotResponse(ResponseSchema):
    """Validated read-only execution status."""

    project_id: NonZeroUUID
    website_id: NonZeroUUID
    execution_id: NonZeroUUID

    current_state: ExecutionState
    state_version: PositiveVersion
    execution_mode: Literal["read_only"]

    @field_validator("current_state")
    @classmethod
    def validate_read_only_state(
        cls,
        value: ExecutionState,
    ) -> ExecutionState:
        if value in UNSUPPORTED_READ_ONLY_STATES:
            raise ValueError("Unsupported read-only execution state.")

        return value

    @computed_field
    @property
    def is_terminal(self) -> bool:
        return self.current_state in TERMINAL_STATES
