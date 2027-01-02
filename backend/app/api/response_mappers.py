"""Explicit mappings from internal results to API responses."""

from app.domain.identity import UserIdentity
from app.domain.workflow_guards import ExecutionSnapshot
from app.schemas.execution import ExecutionSnapshotResponse
from app.schemas.project import ProjectResponse
from app.schemas.user import UserIdentityResponse
from app.schemas.website import WebsiteResponse
from app.services.results import ProjectAccessResult, WebsiteLookupResult


class ResponseMappingError(ValueError):
    """Raised when response context is inconsistent."""


def map_user_identity(
    identity: UserIdentity,
) -> UserIdentityResponse:
    return UserIdentityResponse(
        user_id=identity.user_id,
        status=identity.status,
    )


def map_project_response(
    result: ProjectAccessResult,
) -> ProjectResponse:
    project = result.project

    if (
        result.membership.scope != project.scope
        or result.membership.user_id != result.actor.user_id
    ):
        raise ResponseMappingError("Project response context mismatch.")

    return ProjectResponse(
        project_id=project.scope.project_id,
        project_name=project.project_name,
        description=project.description,
        status=project.status.value,
    )


def map_website_response(
    result: WebsiteLookupResult,
) -> WebsiteResponse:
    website = result.website

    if website.scope.project_scope != result.project_access.project.scope:
        raise ResponseMappingError("Website response scope mismatch.")

    return WebsiteResponse(
        project_id=website.scope.project_id,
        website_id=website.scope.website_id,
        website_name=website.website_name,
        base_url=website.base_url,
        normalized_origin=website.normalized_origin,
        environment=website.environment.value,
        status=website.status.value,
        verification_status=website.verification_status.value,
    )


def map_execution_response(
    snapshot: ExecutionSnapshot,
) -> ExecutionSnapshotResponse:
    return ExecutionSnapshotResponse(
        project_id=snapshot.scope.project_id,
        website_id=snapshot.scope.website_id,
        execution_id=snapshot.scope.execution_id,
        current_state=snapshot.state,
        state_version=snapshot.state_version,
        execution_mode="read_only",
    )
