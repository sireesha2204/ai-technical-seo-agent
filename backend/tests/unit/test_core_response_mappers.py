"""Verify explicit core API response mappings."""

from dataclasses import replace
from datetime import UTC, datetime
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.api.response_mappers import (
    ResponseMappingError,
    map_execution_response,
    map_project_response,
    map_user_identity,
    map_website_response,
)
from app.core.security.models import UserRole
from app.domain.execution_state import ExecutionState
from app.domain.identity import UserIdentity
from app.domain.membership import ProjectMembership
from app.domain.project import ProjectEntity, ProjectStatus
from app.domain.scope import ExecutionScope, ProjectScope, WebsiteScope
from app.domain.website import (
    WebsiteEntity,
    WebsiteEnvironment,
    WebsiteStatus,
    WebsiteVerificationStatus,
)
from app.domain.workflow_guards import ExecutionSnapshot
from app.services.results import ProjectAccessResult, WebsiteLookupResult

pytestmark = pytest.mark.unit

NOW = datetime(2027, 1, 2, 9, tzinfo=UTC)


@pytest.fixture
def project_access() -> ProjectAccessResult:
    actor = UserIdentity(
        user_id=uuid4(),
        status="active",
    )

    scope = ProjectScope(uuid4())

    project = ProjectEntity(
        scope=scope,
        owner_user_id=actor.user_id,
        project_name="Technical SEO Project",
        description="Synthetic mapping test",
        status=ProjectStatus.ACTIVE,
    )

    membership = ProjectMembership(
        membership_id=uuid4(),
        scope=scope,
        user_id=actor.user_id,
        role=UserRole.SEO_ENGINEER,
        role_is_active=True,
        status="active",
        granted_at=NOW,
    )

    return ProjectAccessResult(
        actor=actor,
        project=project,
        membership=membership,
        role=UserRole.SEO_ENGINEER,
    )


@pytest.fixture
def website_lookup(
    project_access: ProjectAccessResult,
) -> WebsiteLookupResult:
    website = WebsiteEntity(
        scope=WebsiteScope(
            project_access.project.scope.project_id,
            uuid4(),
        ),
        website_name="Example Website",
        base_url="https://example.com/",
        normalized_origin="https://example.com",
        environment=WebsiteEnvironment.DEVELOPMENT,
        status=WebsiteStatus.ACTIVE,
        verification_status=WebsiteVerificationStatus.VERIFIED,
    )

    return WebsiteLookupResult(
        project_access=project_access,
        website=website,
    )


def test_user_identity_mapping() -> None:
    identity = UserIdentity(uuid4(), "active")
    result = map_user_identity(identity)

    assert result.model_dump(mode="json") == {
        "user_id": str(identity.user_id),
        "status": "active",
    }


def test_inactive_identity_mapping_rejected() -> None:
    identity = UserIdentity(uuid4(), "inactive")

    with pytest.raises(ValidationError):
        map_user_identity(identity)


def test_project_response_mapping(
    project_access: ProjectAccessResult,
) -> None:
    result = map_project_response(project_access)

    assert result.project_id == project_access.project.scope.project_id

    assert set(result.model_dump()) == {
        "project_id",
        "project_name",
        "description",
        "status",
    }


def test_mismatched_project_membership(
    project_access: ProjectAccessResult,
) -> None:
    membership = replace(
        project_access.membership,
        scope=ProjectScope(uuid4()),
    )

    with pytest.raises(ResponseMappingError):
        map_project_response(replace(project_access, membership=membership))


def test_website_response_mapping(
    website_lookup: WebsiteLookupResult,
) -> None:
    result = map_website_response(website_lookup)

    assert result.website_id == website_lookup.website.scope.website_id
    assert result.normalized_origin == "https://example.com"

    assert set(result.model_dump()) == {
        "project_id",
        "website_id",
        "website_name",
        "base_url",
        "normalized_origin",
        "environment",
        "status",
        "verification_status",
    }


def test_cross_project_website_mapping_rejected(
    website_lookup: WebsiteLookupResult,
) -> None:
    website = replace(
        website_lookup.website,
        scope=WebsiteScope(
            uuid4(),
            website_lookup.website.scope.website_id,
        ),
    )

    with pytest.raises(ResponseMappingError):
        map_website_response(replace(website_lookup, website=website))


def test_pending_website_status_preserved(
    website_lookup: WebsiteLookupResult,
) -> None:
    website = replace(
        website_lookup.website,
        verification_status=WebsiteVerificationStatus.PENDING,
    )

    result = map_website_response(replace(website_lookup, website=website))

    assert result.verification_status == "pending"


def test_execution_response_mapping() -> None:
    snapshot = ExecutionSnapshot(
        scope=ExecutionScope(uuid4(), uuid4(), uuid4()),
        state=ExecutionState.RUNNING,
        state_version=3,
    )

    result = map_execution_response(snapshot)

    assert result.execution_id == snapshot.scope.execution_id
    assert result.state_version == 3
    assert result.is_terminal is False


def test_terminal_execution_mapping() -> None:
    snapshot = ExecutionSnapshot(
        scope=ExecutionScope(uuid4(), uuid4(), uuid4()),
        state=ExecutionState.COMPLETED,
        state_version=5,
    )

    result = map_execution_response(snapshot)

    assert result.is_terminal is True


def test_modification_execution_mapping_rejected() -> None:
    snapshot = ExecutionSnapshot(
        scope=ExecutionScope(uuid4(), uuid4(), uuid4()),
        state=ExecutionState.MODIFYING,
        state_version=3,
    )

    with pytest.raises(ValidationError):
        map_execution_response(snapshot)
