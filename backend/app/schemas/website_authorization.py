"""Read-only website authorization API contracts."""

from typing import Literal, Self

from pydantic import AwareDatetime, model_validator

from app.schemas.common import NonZeroUUID, ResponseSchema
from app.schemas.website import WebsitePath


class WebsiteAuthorizationPath(WebsitePath):
    """Identify an authorization within explicit website scope."""

    authorization_id: NonZeroUUID


class WebsiteReadAuthorizationResponse(ResponseSchema):
    """Metadata from a successfully evaluated read authorization."""

    project_id: NonZeroUUID
    website_id: NonZeroUUID
    authorization_id: NonZeroUUID

    authorization_status: Literal["verified"]
    operation: Literal["read"]

    verified_at: AwareDatetime
    expires_at: AwareDatetime | None = None

    @model_validator(mode="after")
    def validate_authorization_dates(self) -> Self:
        if self.expires_at is not None and self.expires_at <= self.verified_at:
            raise ValueError("Expiration must follow verification.")

        return self
