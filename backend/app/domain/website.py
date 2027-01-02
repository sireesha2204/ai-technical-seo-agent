"""Website registration and lifecycle domain rules."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Self
from urllib.parse import urlsplit

from app.core.security.url_validator import (
    URLValidationError,
    URLValidator,
    ValidatedURL,
)
from app.domain.exceptions import DomainError
from app.domain.scope import WebsiteScope


class WebsiteStatus(StrEnum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ARCHIVED = "archived"


class WebsiteEnvironment(StrEnum):
    DEVELOPMENT = "DEVELOPMENT"
    STAGING = "STAGING"
    PRODUCTION = "PRODUCTION"


class WebsiteVerificationStatus(StrEnum):
    PENDING = "pending"
    VERIFIED = "verified"
    FAILED = "failed"
    REVOKED = "revoked"


class InvalidWebsiteError(DomainError):
    """Raised when website attributes are invalid."""

    code = "INVALID_WEBSITE"


class WebsiteNotActiveError(DomainError):
    """Raised when a website is not operationally active."""

    code = "WEBSITE_NOT_ACTIVE"

    def __init__(self) -> None:
        super().__init__("The website is not active.")


def validate_base_url(value: str) -> ValidatedURL:
    if not isinstance(value, str):
        raise InvalidWebsiteError("Website URL must be text.")

    try:
        if len(value.encode("utf-8")) > 2048:
            raise InvalidWebsiteError("Website URL is too long.")

        target = URLValidator().validate(value)

    except (URLValidationError, UnicodeError):
        raise InvalidWebsiteError("Website URL is invalid.") from None

    if urlsplit(target.normalized_url).query:
        raise InvalidWebsiteError("Website registration URL cannot contain a query.")

    return target


@dataclass(frozen=True, slots=True)
class WebsiteEntity:
    """Business representation of a registered website."""

    scope: WebsiteScope
    website_name: str
    base_url: str
    normalized_origin: str
    environment: WebsiteEnvironment
    status: WebsiteStatus
    verification_status: WebsiteVerificationStatus

    def __post_init__(self) -> None:
        if not isinstance(self.scope, WebsiteScope):
            raise InvalidWebsiteError("Website scope is required.")

        if (
            not isinstance(self.website_name, str)
            or not self.website_name.strip()
            or len(self.website_name) > 150
        ):
            raise InvalidWebsiteError("Invalid website name.")

        if not isinstance(self.environment, WebsiteEnvironment):
            raise InvalidWebsiteError("Invalid website environment.")

        if not isinstance(self.status, WebsiteStatus):
            raise InvalidWebsiteError("Invalid website status.")

        if not isinstance(
            self.verification_status,
            WebsiteVerificationStatus,
        ):
            raise InvalidWebsiteError("Invalid verification status.")

        target = validate_base_url(self.base_url)

        expected_origin = f"{target.scheme}://{target.hostname}"

        if self.normalized_origin != expected_origin:
            raise InvalidWebsiteError("Website origin does not match the registered URL.")

    @classmethod
    def create_registration(
        cls,
        scope: WebsiteScope,
        website_name: str,
        base_url: str,
        environment: WebsiteEnvironment,
    ) -> Self:
        target = validate_base_url(base_url)

        return cls(
            scope=scope,
            website_name=website_name,
            base_url=target.normalized_url,
            normalized_origin=(f"{target.scheme}://{target.hostname}"),
            environment=environment,
            status=WebsiteStatus.INACTIVE,
            verification_status=WebsiteVerificationStatus.PENDING,
        )

    @property
    def is_active(self) -> bool:
        return self.status == WebsiteStatus.ACTIVE

    def require_active(self) -> None:
        if not self.is_active:
            raise WebsiteNotActiveError()
