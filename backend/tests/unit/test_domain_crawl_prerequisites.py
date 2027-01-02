"""Verify combined website crawl domain prerequisites."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from uuid import uuid4

import pytest

from app.core.security.models import OperationType, UserRole
from app.domain.crawl_configuration import (
    CrawlLimitExceededError,
    CrawlLimits,
    WebsiteCrawlConfiguration,
)
from app.domain.crawl_prerequisites import CrawlPrerequisites
from app.domain.exceptions import ScopeMismatchError
from app.domain.identity import IdentityInactiveError, UserIdentity
from app.domain.membership import (
    MembershipDeniedError,
    ProjectMembership,
)
from app.domain.project import (
    ProjectEntity,
    ProjectNotActiveError,
    ProjectStatus,
)
from app.domain.scope import ProjectScope, WebsiteScope
from app.domain.website import (
    WebsiteEntity,
    WebsiteEnvironment,
    WebsiteNotActiveError,
    WebsiteStatus,
)
from app.domain.website_authorization import (
    WebsiteAuthorizationDeniedError,
    WebsiteAuthorizationGrant,
)

pytestmark = pytest.mark.unit

NOW = datetime(2026, 12, 31, 10, 0, tzinfo=UTC)


@pytest.fixture
def prerequisites() -> CrawlPrerequisites:
    actor = UserIdentity(uuid4(), "active")
    project_scope = ProjectScope(uuid4())

    website_scope = WebsiteScope(
        project_scope.project_id,
        uuid4(),
    )

    project = ProjectEntity(
        scope=project_scope,
        owner_user_id=actor.user_id,
        project_name="Example SEO Project",
        description="Synthetic test project",
        status=ProjectStatus.ACTIVE,
    )

    membership = ProjectMembership(
        membership_id=uuid4(),
        scope=project_scope,
        user_id=actor.user_id,
        role=UserRole.SEO_ENGINEER,
        role_is_active=True,
        status="active",
        granted_at=NOW - timedelta(days=1),
    )

    website = WebsiteEntity.create_registration(
        scope=website_scope,
        website_name="Example Website",
        base_url="https://example.com",
        environment=WebsiteEnvironment.DEVELOPMENT,
    )

    website = replace(
        website,
        status=WebsiteStatus.ACTIVE,
    )

    authorization = WebsiteAuthorizationGrant(
        authorization_id=uuid4(),
        scope=website_scope,
        status="verified",
        authorized_origins=frozenset({"https://example.com"}),
        allowed_operations=frozenset({OperationType.READ}),
        evidence_reference="synthetic-evidence",
        created_at=NOW - timedelta(days=2),
        verified_at=NOW - timedelta(days=1),
        expires_at=NOW + timedelta(days=1),
    )

    limits = CrawlLimits(
        max_pages=100,
        max_depth=5,
        request_timeout_seconds=10,
        requests_per_second=Decimal("2"),
    )

    configuration = WebsiteCrawlConfiguration(
        scope=website_scope,
        configuration_version=1,
        limits=limits,
        respect_robots_txt=True,
        allowed_resource_origins=frozenset(),
    )

    return CrawlPrerequisites(
        actor=actor,
        project=project,
        membership=membership,
        website=website,
        authorization=authorization,
        configuration=configuration,
        global_limits=limits,
    )


def test_valid_crawl_prerequisites(
    prerequisites: CrawlPrerequisites,
) -> None:
    result = prerequisites.validate(
        "https://example.com/about",
        NOW,
    )

    assert result.role == UserRole.SEO_ENGINEER
    assert result.scope == prerequisites.website.scope
    assert result.normalized_url == "https://example.com/about"


def test_inactive_project(
    prerequisites: CrawlPrerequisites,
) -> None:
    modified = replace(
        prerequisites,
        project=replace(
            prerequisites.project,
            status=ProjectStatus.INACTIVE,
        ),
    )

    with pytest.raises(ProjectNotActiveError):
        modified.validate("https://example.com/", NOW)


def test_inactive_actor(
    prerequisites: CrawlPrerequisites,
) -> None:
    modified = replace(
        prerequisites,
        actor=replace(
            prerequisites.actor,
            status="inactive",
        ),
    )

    with pytest.raises(IdentityInactiveError):
        modified.validate("https://example.com/", NOW)


def test_revoked_membership(
    prerequisites: CrawlPrerequisites,
) -> None:
    modified = replace(
        prerequisites,
        membership=replace(
            prerequisites.membership,
            revoked_at=NOW,
        ),
    )

    with pytest.raises(MembershipDeniedError):
        modified.validate("https://example.com/", NOW)


def test_cross_project_website(
    prerequisites: CrawlPrerequisites,
) -> None:
    modified = replace(
        prerequisites,
        website=replace(
            prerequisites.website,
            scope=WebsiteScope(uuid4(), uuid4()),
        ),
    )

    with pytest.raises(ScopeMismatchError):
        modified.validate("https://example.com/", NOW)


def test_inactive_website(
    prerequisites: CrawlPrerequisites,
) -> None:
    modified = replace(
        prerequisites,
        website=replace(
            prerequisites.website,
            status=WebsiteStatus.INACTIVE,
        ),
    )

    with pytest.raises(WebsiteNotActiveError):
        modified.validate("https://example.com/", NOW)


def test_pending_authorization(
    prerequisites: CrawlPrerequisites,
) -> None:
    modified = replace(
        prerequisites,
        authorization=replace(
            prerequisites.authorization,
            status="pending",
        ),
    )

    with pytest.raises(WebsiteAuthorizationDeniedError):
        modified.validate("https://example.com/", NOW)


def test_crawl_policy_limit_exceeded(
    prerequisites: CrawlPrerequisites,
) -> None:
    modified = replace(
        prerequisites,
        global_limits=replace(
            prerequisites.global_limits,
            max_pages=10,
        ),
    )

    with pytest.raises(CrawlLimitExceededError):
        modified.validate("https://example.com/", NOW)


def test_outside_authorized_origin(
    prerequisites: CrawlPrerequisites,
) -> None:
    with pytest.raises(WebsiteAuthorizationDeniedError):
        prerequisites.validate(
            "https://other-example.com/",
            NOW,
        )
