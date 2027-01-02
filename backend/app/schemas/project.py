"""Project request and response schemas."""

from typing import Annotated, Literal

from pydantic import Field, field_validator

from app.schemas.common import (
    NonZeroUUID,
    RequestSchema,
    ResponseSchema,
)


class ProjectPath(RequestSchema):
    """Project identifier supplied through a scoped API path."""

    project_id: NonZeroUUID


class ProjectResponse(ResponseSchema):
    """Validated project metadata."""

    project_id: NonZeroUUID
    project_name: Annotated[str, Field(min_length=1, max_length=150)]
    description: str
    status: Literal["active", "inactive", "archived"]

    @field_validator("project_name")
    @classmethod
    def validate_project_name(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Project name cannot be blank.")

        return value
