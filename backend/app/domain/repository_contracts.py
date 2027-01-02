"""Persistence-independent repository contracts."""

from typing import Protocol
from uuid import UUID

from app.domain.crawl_configuration import WebsiteCrawlConfiguration
from app.domain.identity import UserIdentity
from app.domain.membership import ProjectMembership
from app.domain.project import ProjectEntity
from app.domain.scope import ExecutionScope, ProjectScope, WebsiteScope
from app.domain.website import WebsiteEntity
from app.domain.website_authorization import WebsiteAuthorizationGrant
from app.domain.workflow_guards import ExecutionSnapshot


class UserRepository(Protocol):
    """Retrieve application user identities."""

    def get_by_id(self, user_id: UUID) -> UserIdentity | None:
        """Return identity without exposing authentication credentials."""
        ...


class ProjectRepository(Protocol):
    """Retrieve project-scoped domain entities."""

    def get_by_scope(self, scope: ProjectScope) -> ProjectEntity | None:
        """Return the requested project."""
        ...


class ProjectMembershipRepository(Protocol):
    """Retrieve user membership within the requested project."""

    def get_for_user(
        self,
        scope: ProjectScope,
        user_id: UUID,
    ) -> ProjectMembership | None:
        """Return membership and associated role information."""
        ...


class WebsiteRepository(Protocol):
    """Retrieve websites within explicit project scope."""

    def get_by_scope(self, scope: WebsiteScope) -> WebsiteEntity | None:
        """Return a website matching both project and website IDs."""
        ...


class WebsiteAuthorizationRepository(Protocol):
    """Retrieve scoped website authorization grants."""

    def get_by_id(
        self,
        scope: WebsiteScope,
        authorization_id: UUID,
    ) -> WebsiteAuthorizationGrant | None:
        """Return the exact scoped authorization record."""
        ...


class WebsiteConfigurationRepository(Protocol):
    """Retrieve immutable website configuration versions."""

    def get_by_version(
        self,
        scope: WebsiteScope,
        configuration_version: int,
    ) -> WebsiteCrawlConfiguration | None:
        """Return the exact requested configuration version."""
        ...


class ExecutionRepository(Protocol):
    """Retrieve scoped execution state."""

    def get_read_only_snapshot(
        self,
        scope: ExecutionScope,
    ) -> ExecutionSnapshot | None:
        """Return a matching read-only execution snapshot."""
        ...
