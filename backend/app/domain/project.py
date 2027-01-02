"""Framework-independent project domain entity."""

from dataclasses import dataclass
from enum import StrEnum
from uuid import UUID

from app.domain.exceptions import (
    DomainError,
    InvalidIdentifierError,
)
from app.domain.scope import ProjectScope


class ProjectStatus(StrEnum):
    """Canonical project lifecycle status."""

    ACTIVE = "active"
    INACTIVE = "inactive"
    ARCHIVED = "archived"


class InvalidProjectError(DomainError):
    """Raised for invalid project attributes."""

    code = "INVALID_PROJECT"


class ProjectNotActiveError(DomainError):
    """Raised when a project is not eligible for new operations."""

    code = "PROJECT_NOT_ACTIVE"

    def __init__(self) -> None:
        super().__init__("The project is not eligible for new SEO operations.")


@dataclass(frozen=True, slots=True)
class ProjectEntity:
    """Business representation of a technical SEO project."""

    scope: ProjectScope
    owner_user_id: UUID
    project_name: str
    description: str
    status: ProjectStatus

    def __post_init__(self) -> None:
        if not isinstance(self.scope, ProjectScope):
            raise InvalidProjectError("A valid project scope is required.")

        if not isinstance(self.owner_user_id, UUID) or self.owner_user_id.int == 0:
            raise InvalidIdentifierError("owner_user_id")

        if not isinstance(self.project_name, str):
            raise InvalidProjectError("Project name must be text.")

        if not self.project_name.strip():
            raise InvalidProjectError("Project name cannot be empty.")

        if len(self.project_name) > 150:
            raise InvalidProjectError("Project name exceeds 150 characters.")

        if not isinstance(self.description, str):
            raise InvalidProjectError("Project description must be text.")

        if not isinstance(self.status, ProjectStatus):
            raise InvalidProjectError("Invalid project status.")

    @property
    def is_active(self) -> bool:
        return self.status == ProjectStatus.ACTIVE

    def require_active(self) -> None:
        if not self.is_active:
            raise ProjectNotActiveError()
