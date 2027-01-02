"""Internal application service result contracts."""

from dataclasses import dataclass

from app.core.security.models import UserRole
from app.domain.identity import UserIdentity
from app.domain.membership import ProjectMembership
from app.domain.project import ProjectEntity
from app.domain.website import WebsiteEntity


@dataclass(frozen=True, slots=True)
class ProjectAccessResult:
    """Project membership context evaluated by a service."""

    actor: UserIdentity
    project: ProjectEntity
    membership: ProjectMembership
    role: UserRole


@dataclass(frozen=True, slots=True)
class WebsiteLookupResult:
    """Scoped website information without crawl permission."""

    project_access: ProjectAccessResult
    website: WebsiteEntity
