"""Shared API schema validation foundations."""

from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field

MAX_INTEGER_VERSION = 2_147_483_647


def validate_nonzero_uuid(value: object) -> UUID:
    """Accept valid UUID identifiers and reject empty identifiers."""

    if isinstance(value, UUID):
        identifier = value

    elif isinstance(value, str):
        try:
            identifier = UUID(value)
        except ValueError:
            raise ValueError("Invalid UUID identifier.") from None

    else:
        raise ValueError("Invalid UUID identifier.")

    if identifier.int == 0:
        raise ValueError("Empty UUID identifiers are not allowed.")

    return identifier


NonZeroUUID = Annotated[
    UUID,
    BeforeValidator(validate_nonzero_uuid),
]

PositiveVersion = Annotated[
    int,
    Field(
        strict=True,
        ge=1,
        le=MAX_INTEGER_VERSION,
    ),
]


class RequestSchema(BaseModel):
    """Strict base contract for external request data."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        frozen=True,
        hide_input_in_errors=True,
    )


class ResponseSchema(BaseModel):
    """Explicit and validated API response contract."""

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        frozen=True,
        from_attributes=False,
        hide_input_in_errors=True,
    )
