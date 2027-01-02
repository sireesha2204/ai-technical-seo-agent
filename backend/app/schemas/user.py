"""User identity response schemas."""

from typing import Literal

from app.schemas.common import NonZeroUUID, ResponseSchema


class UserIdentityResponse(ResponseSchema):
    """Public representation of a resolved active identity."""

    user_id: NonZeroUUID
    status: Literal["active"]
