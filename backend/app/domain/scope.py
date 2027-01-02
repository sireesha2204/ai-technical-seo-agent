"""Immutable domain scope value objects."""

from dataclasses import dataclass
from uuid import UUID

from app.domain.exceptions import (
    InvalidIdentifierError,
    ScopeMismatchError,
)


def _require_uuid(value: UUID, field: str) -> None:
    if not isinstance(value, UUID) or value.int == 0:
        raise InvalidIdentifierError(field)


@dataclass(frozen=True, slots=True)
class ProjectScope:
    """Project identity boundary."""

    project_id: UUID

    def __post_init__(self) -> None:
        _require_uuid(self.project_id, "project_id")


@dataclass(frozen=True, slots=True)
class WebsiteScope:
    """Website identity within a project."""

    project_id: UUID
    website_id: UUID

    def __post_init__(self) -> None:
        _require_uuid(self.project_id, "project_id")
        _require_uuid(self.website_id, "website_id")

    @property
    def project_scope(self) -> ProjectScope:
        return ProjectScope(self.project_id)

    def require_project(
        self,
        expected: ProjectScope,
    ) -> None:
        if self.project_scope != expected:
            raise ScopeMismatchError()


@dataclass(frozen=True, slots=True)
class ExecutionScope:
    """Execution identity within a project and website."""

    project_id: UUID
    website_id: UUID
    execution_id: UUID

    def __post_init__(self) -> None:
        _require_uuid(self.project_id, "project_id")
        _require_uuid(self.website_id, "website_id")
        _require_uuid(self.execution_id, "execution_id")

    @property
    def website_scope(self) -> WebsiteScope:
        return WebsiteScope(
            project_id=self.project_id,
            website_id=self.website_id,
        )

    @property
    def project_scope(self) -> ProjectScope:
        return ProjectScope(self.project_id)

    def require_website(
        self,
        expected: WebsiteScope,
    ) -> None:
        if self.website_scope != expected:
            raise ScopeMismatchError()
