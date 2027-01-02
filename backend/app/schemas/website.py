"""Website API request and response contracts."""

from typing import Annotated, Literal, Self

from pydantic import AfterValidator, Field, model_validator

from app.core.security.url_validator import URLValidationError, URLValidator
from app.schemas.common import (
    NonZeroUUID,
    RequestSchema,
    ResponseSchema,
)


def validate_website_name(value: str) -> str:
    if not value.strip():
        raise ValueError("Website name cannot be blank.")

    return value


def validate_public_website_url(value: str) -> str:
    if len(value.encode("utf-8")) > 2048:
        raise ValueError("Website URL exceeds the supported size.")

    try:
        URLValidator().validate(value)
    except URLValidationError:
        raise ValueError("Invalid website URL.") from None

    return value


def validate_base_url(value: str) -> str:
    if "?" in value or "#" in value:
        raise ValueError("Base URL cannot contain a query or fragment.")

    return value


WebsiteName = Annotated[
    str,
    Field(min_length=1, max_length=150),
    AfterValidator(validate_website_name),
]

WebsiteURL = Annotated[
    str,
    Field(min_length=1, max_length=2048),
    AfterValidator(validate_public_website_url),
]

WebsiteBaseURL = Annotated[
    WebsiteURL,
    AfterValidator(validate_base_url),
]

WebsiteEnvironmentValue = Literal[
    "DEVELOPMENT",
    "STAGING",
    "PRODUCTION",
]

WebsiteStatusValue = Literal[
    "active",
    "inactive",
    "archived",
]

WebsiteVerificationValue = Literal[
    "pending",
    "verified",
    "failed",
    "revoked",
]


class WebsitePath(RequestSchema):
    """Explicit project and website API path identifiers."""

    project_id: NonZeroUUID
    website_id: NonZeroUUID


class WebsiteRegistrationRequest(RequestSchema):
    """Validated website registration input."""

    website_name: WebsiteName
    base_url: WebsiteBaseURL
    environment: WebsiteEnvironmentValue


class WebsiteResponse(ResponseSchema):
    """Validated website metadata response."""

    project_id: NonZeroUUID
    website_id: NonZeroUUID
    website_name: WebsiteName
    base_url: WebsiteBaseURL
    normalized_origin: WebsiteBaseURL
    environment: WebsiteEnvironmentValue
    status: WebsiteStatusValue
    verification_status: WebsiteVerificationValue

    @model_validator(mode="after")
    def validate_origin_consistency(self) -> Self:
        target = URLValidator().validate(self.base_url)

        expected_origin = f"{target.scheme}://{target.hostname}"

        if self.normalized_origin != expected_origin:
            raise ValueError("Website origin does not match base URL.")

        return self
