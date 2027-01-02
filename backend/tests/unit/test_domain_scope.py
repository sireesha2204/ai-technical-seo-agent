"""Verify immutable domain scope contracts."""

from dataclasses import FrozenInstanceError
from uuid import UUID, uuid4

import pytest

from app.domain.exceptions import (
    InvalidIdentifierError,
    ScopeMismatchError,
)
from app.domain.scope import (
    ExecutionScope,
    ProjectScope,
    WebsiteScope,
)

pytestmark = pytest.mark.unit


def test_scope_hierarchy() -> None:
    project_id = uuid4()
    website_id = uuid4()

    project = ProjectScope(project_id)
    website = WebsiteScope(project_id, website_id)
    execution = ExecutionScope(
        project_id,
        website_id,
        uuid4(),
    )

    assert website.project_scope == project
    assert execution.project_scope == project
    assert execution.website_scope == website

    website.require_project(project)
    execution.require_website(website)


def test_invalid_project_id() -> None:
    with pytest.raises(InvalidIdentifierError):
        ProjectScope(UUID(int=0))


def test_invalid_website_id() -> None:
    with pytest.raises(InvalidIdentifierError):
        WebsiteScope(uuid4(), UUID(int=0))


def test_invalid_execution_id() -> None:
    with pytest.raises(InvalidIdentifierError):
        ExecutionScope(
            uuid4(),
            uuid4(),
            UUID(int=0),
        )


def test_project_scope_mismatch() -> None:
    website = WebsiteScope(uuid4(), uuid4())

    with pytest.raises(ScopeMismatchError):
        website.require_project(ProjectScope(uuid4()))


def test_website_scope_mismatch() -> None:
    project_id = uuid4()

    execution = ExecutionScope(
        project_id,
        uuid4(),
        uuid4(),
    )

    with pytest.raises(ScopeMismatchError):
        execution.require_website(WebsiteScope(project_id, uuid4()))


def test_scope_value_equality() -> None:
    project_id = uuid4()

    assert ProjectScope(project_id) == ProjectScope(project_id)

    assert hash(ProjectScope(project_id)) == hash(ProjectScope(project_id))


def test_scope_is_immutable() -> None:
    scope = ProjectScope(uuid4())

    with pytest.raises(FrozenInstanceError):
        scope.project_id = uuid4()
