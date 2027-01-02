"""Verify core repository interface signatures."""

from inspect import signature
from typing import get_type_hints
from uuid import UUID

import pytest

from app.domain.crawl_configuration import WebsiteCrawlConfiguration
from app.domain.identity import UserIdentity
from app.domain.membership import ProjectMembership
from app.domain.project import ProjectEntity
from app.domain.repository_contracts import (
    ExecutionRepository,
    ProjectMembershipRepository,
    ProjectRepository,
    UserRepository,
    WebsiteAuthorizationRepository,
    WebsiteConfigurationRepository,
    WebsiteRepository,
)
from app.domain.scope import ExecutionScope, ProjectScope, WebsiteScope
from app.domain.website import WebsiteEntity
from app.domain.website_authorization import WebsiteAuthorizationGrant
from app.domain.workflow_guards import ExecutionSnapshot

pytestmark = pytest.mark.unit


def test_user_repository_contract() -> None:
    method = UserRepository.get_by_id

    assert tuple(signature(method).parameters) == (
        "self",
        "user_id",
    )

    hints = get_type_hints(method)

    assert hints["user_id"] is UUID
    assert hints["return"] == UserIdentity | None


def test_project_repository_contract() -> None:
    method = ProjectRepository.get_by_scope

    assert tuple(signature(method).parameters) == (
        "self",
        "scope",
    )

    hints = get_type_hints(method)

    assert hints["scope"] is ProjectScope
    assert hints["return"] == ProjectEntity | None


def test_membership_repository_contract() -> None:
    method = ProjectMembershipRepository.get_for_user

    assert tuple(signature(method).parameters) == (
        "self",
        "scope",
        "user_id",
    )

    hints = get_type_hints(method)

    assert hints["scope"] is ProjectScope
    assert hints["user_id"] is UUID
    assert hints["return"] == ProjectMembership | None


def test_website_repository_contract() -> None:
    method = WebsiteRepository.get_by_scope

    assert tuple(signature(method).parameters) == (
        "self",
        "scope",
    )

    hints = get_type_hints(method)

    assert hints["scope"] is WebsiteScope
    assert hints["return"] == WebsiteEntity | None


def test_authorization_repository_contract() -> None:
    method = WebsiteAuthorizationRepository.get_by_id

    assert tuple(signature(method).parameters) == (
        "self",
        "scope",
        "authorization_id",
    )

    hints = get_type_hints(method)

    assert hints["scope"] is WebsiteScope
    assert hints["authorization_id"] is UUID
    assert hints["return"] == WebsiteAuthorizationGrant | None


def test_configuration_repository_contract() -> None:
    method = WebsiteConfigurationRepository.get_by_version

    assert tuple(signature(method).parameters) == (
        "self",
        "scope",
        "configuration_version",
    )

    hints = get_type_hints(method)

    assert hints["scope"] is WebsiteScope
    assert hints["configuration_version"] is int
    assert hints["return"] == WebsiteCrawlConfiguration | None


def test_execution_repository_contract() -> None:
    method = ExecutionRepository.get_read_only_snapshot

    assert tuple(signature(method).parameters) == (
        "self",
        "scope",
    )

    hints = get_type_hints(method)

    assert hints["scope"] is ExecutionScope
    assert hints["return"] == ExecutionSnapshot | None
