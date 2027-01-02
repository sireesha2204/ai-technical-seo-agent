"""Verify user and project API contracts."""

from uuid import UUID, uuid4

import pytest
from pydantic import ValidationError

from app.schemas.project import ProjectPath, ProjectResponse
from app.schemas.user import UserIdentityResponse

pytestmark = pytest.mark.unit


def test_valid_project_path() -> None:
    identifier = uuid4()

    result = ProjectPath(project_id=identifier)

    assert result.project_id == identifier


def test_project_path_rejects_actor() -> None:
    with pytest.raises(ValidationError):
        ProjectPath.model_validate(
            {
                "project_id": uuid4(),
                "actor_user_id": uuid4(),
            }
        )


@pytest.mark.parametrize(
    "identifier",
    [UUID(int=0), "invalid", None],
)
def test_invalid_project_identifier(identifier: object) -> None:
    with pytest.raises(ValidationError):
        ProjectPath.model_validate({"project_id": identifier})


def test_active_user_response() -> None:
    identifier = uuid4()

    response = UserIdentityResponse(
        user_id=identifier,
        status="active",
    )

    assert response.model_dump(mode="json") == {
        "user_id": str(identifier),
        "status": "active",
    }


@pytest.mark.parametrize(
    "status",
    ["inactive", "blocked", "unknown"],
)
def test_ineligible_identity_response(status: str) -> None:
    with pytest.raises(ValidationError):
        UserIdentityResponse.model_validate(
            {
                "user_id": uuid4(),
                "status": status,
            }
        )


@pytest.mark.parametrize(
    "field",
    [
        "password_hash",
        "authentication_subject",
        "access_token",
    ],
)
def test_sensitive_user_fields_rejected(field: str) -> None:
    with pytest.raises(ValidationError):
        UserIdentityResponse.model_validate(
            {
                "user_id": uuid4(),
                "status": "active",
                field: "synthetic-value",
            }
        )


@pytest.mark.parametrize(
    "status",
    ["active", "inactive", "archived"],
)
def test_project_response(status: str) -> None:
    result = ProjectResponse.model_validate(
        {
            "project_id": uuid4(),
            "project_name": "Technical SEO Project",
            "description": "Website analysis project",
            "status": status,
        }
    )

    assert result.status == status


@pytest.mark.parametrize(
    "name",
    ["", "   ", "a" * 151],
)
def test_invalid_project_name(name: str) -> None:
    with pytest.raises(ValidationError):
        ProjectResponse.model_validate(
            {
                "project_id": uuid4(),
                "project_name": name,
                "description": "Test project",
                "status": "active",
            }
        )


def test_invalid_project_status() -> None:
    with pytest.raises(ValidationError):
        ProjectResponse.model_validate(
            {
                "project_id": uuid4(),
                "project_name": "Test Project",
                "description": "Test description",
                "status": "unknown",
            }
        )


def test_unexpected_project_response_field() -> None:
    with pytest.raises(ValidationError):
        ProjectResponse.model_validate(
            {
                "project_id": uuid4(),
                "project_name": "Test Project",
                "description": "Test description",
                "status": "active",
                "internal_permissions": ["modify"],
            }
        )
