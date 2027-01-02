"""Typed application service requests."""

from dataclasses import dataclass
from uuid import UUID

from app.domain.exceptions import (
    DomainError,
    InvalidIdentifierError,
)
from app.domain.scope import ProjectScope, WebsiteScope


class InvalidServiceRequestError(DomainError):
    """Raised when application request data is invalid."""

    code = "INVALID_SERVICE_REQUEST"


@dataclass(frozen=True, slots=True)
class ActorReference:
    """Internal actor reference, not proof of authentication."""

    user_id: UUID

    def __post_init__(self) -> None:
        if not isinstance(self.user_id, UUID) or self.user_id.int == 0:
            raise InvalidIdentifierError("user_id")


@dataclass(frozen=True, slots=True)
class ProjectAccessRequest:
    """Request project membership eligibility evaluation."""

    actor: ActorReference
    scope: ProjectScope

    def __post_init__(self) -> None:
        if not isinstance(self.actor, ActorReference):
            raise InvalidServiceRequestError("Actor reference is required.")

        if not isinstance(self.scope, ProjectScope):
            raise InvalidServiceRequestError("Project scope is required.")


@dataclass(frozen=True, slots=True)
class WebsiteAccessRequest:
    """Request a website within its explicit project scope."""

    actor: ActorReference
    scope: WebsiteScope

    def __post_init__(self) -> None:
        if not isinstance(self.actor, ActorReference):
            raise InvalidServiceRequestError("Actor reference is required.")

        if not isinstance(self.scope, WebsiteScope):
            raise InvalidServiceRequestError("Website scope is required.")


@dataclass(frozen=True, slots=True)
class CrawlEligibilityRequest:
    """Request evaluation before any website crawling."""

    actor: ActorReference
    scope: WebsiteScope
    authorization_id: UUID
    configuration_version: int
    target_url: str

    def __post_init__(self) -> None:
        if not isinstance(self.actor, ActorReference):
            raise InvalidServiceRequestError("Actor reference is required.")

        if not isinstance(self.scope, WebsiteScope):
            raise InvalidServiceRequestError("Website scope is required.")

        if not isinstance(self.authorization_id, UUID) or self.authorization_id.int == 0:
            raise InvalidIdentifierError("authorization_id")

        if (
            not isinstance(
                self.configuration_version,
                int,
            )
            or isinstance(
                self.configuration_version,
                bool,
            )
            or not 1 <= self.configuration_version <= 2147483647
        ):
            raise InvalidServiceRequestError("Invalid configuration version.")

        if not isinstance(self.target_url, str) or not self.target_url.strip():
            raise InvalidServiceRequestError("Target URL is required.")
