"""Verify project domain business rules."""

from uuid import UUID, uuid4

import pytest

from app.domain.exceptions import InvalidIdentifierError
from app.domain.project import (
    InvalidProjectError,
    ProjectEntity,
    ProjectNotActiveError,
    ProjectStatus,
)
from app.domain.scope import ProjectScope

pytestmark = pytest.mark.unit


def make_project(
    name: str = "Technical SEO Project",
    status: ProjectStatus = ProjectStatus.ACTIVE,
) -> ProjectEntity:
    return ProjectEntity(
        scope=ProjectScope(uuid4()),
        owner_user_id=uuid4(),
        project_name=name,
        description="Test project",
        status=status,
    )


def test_active_project() -> None:
    project = make_project()

    assert project.is_active is True
    project.require_active()


@pytest.mark.parametrize(
    "status",
    [
        ProjectStatus.INACTIVE,
        ProjectStatus.ARCHIVED,
    ],
)
def test_non_active_project_rejected(
    status: ProjectStatus,
) -> None:
    project = make_project(status=status)

    assert project.is_active is False

    with pytest.raises(ProjectNotActiveError):
        project.require_active()


@pytest.mark.parametrize(
    "name",
    ["", "   ", "x" * 151],
)
def test_invalid_project_name(name: str) -> None:
    with pytest.raises(InvalidProjectError):
        make_project(name=name)


def test_project_name_maximum_length() -> None:
    project = make_project(name="x" * 150)

    assert len(project.project_name) == 150


def test_invalid_project_owner() -> None:
    with pytest.raises(InvalidIdentifierError):
        ProjectEntity(
            scope=ProjectScope(uuid4()),
            owner_user_id=UUID(int=0),
            project_name="Test Project",
            description="Test description",
            status=ProjectStatus.ACTIVE,
        )


def test_invalid_project_status() -> None:
    with pytest.raises(InvalidProjectError):
        ProjectEntity(
            scope=ProjectScope(uuid4()),
            owner_user_id=uuid4(),
            project_name="Test Project",
            description="Test description",
            status="invalid",  # type: ignore[arg-type]
        )


def test_empty_project_description_allowed() -> None:
    project = ProjectEntity(
        scope=ProjectScope(uuid4()),
        owner_user_id=uuid4(),
        project_name="Test Project",
        description="",
        status=ProjectStatus.ACTIVE,
    )

    assert project.description == ""
