"""Live PostgreSQL application service integration tests."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from sqlalchemy import select
from sqlalchemy.engine import Connection
from sqlalchemy.orm import Session

from app.core.security.models import UserRole
from app.domain.crawl_configuration import (
    CrawlLimitExceededError,
    InvalidCrawlConfigurationError,
)
from app.domain.membership import MembershipDeniedError
from app.domain.scope import WebsiteScope
from app.domain.website_authorization import (
    WebsiteAuthorizationDeniedError,
)
from app.infrastructure.database.unit_of_work import (
    SqlAlchemyUnitOfWork,
)
from app.models.access_control import Role
from app.models.project import Project
from app.models.project_member import ProjectMember
from app.models.user import User
from app.models.website import Website
from app.models.website_access import (
    WebsiteAuthorization,
    WebsiteConfiguration,
)
from app.services.commands import (
    ActorReference,
    CrawlEligibilityRequest,
)
from app.services.crawl_eligibility_service import (
    CrawlEligibilityDeniedError,
    CrawlEligibilityService,
)
from app.services.project_access_service import (
    ProjectAccessDeniedError,
)
from app.services.website_access_service import (
    WebsiteAccessDeniedError,
)

pytestmark = pytest.mark.integration

NOW = datetime(2027, 1, 2, 9, 0, tzinfo=UTC)


@pytest.fixture
def request_data(
    db_connection: Connection,
) -> CrawlEligibilityRequest:
    user_id = uuid4()
    project_id = uuid4()
    website_id = uuid4()
    authorization_id = uuid4()

    role_id = db_connection.execute(
        select(Role.id).where(
            Role.role_code == "SEO_ENGINEER",
            Role.scope_type == "PROJECT",
            Role.is_active.is_(True),
        )
    ).scalar_one()

    db_connection.execute(
        User.__table__.insert().values(
            id=user_id,
            email=f"service-{user_id}@example.invalid",
            full_name="Application Service Test User",
            status="active",
        )
    )

    db_connection.execute(
        Project.__table__.insert().values(
            id=project_id,
            project_name="Application Service Test",
            description="Temporary integration project",
            owner_user_id=user_id,
            status="active",
        )
    )

    db_connection.execute(
        ProjectMember.__table__.insert().values(
            id=uuid4(),
            project_id=project_id,
            user_id=user_id,
            role_id=role_id,
            status="active",
            granted_by=user_id,
            granted_at=NOW - timedelta(days=1),
            expires_at=NOW + timedelta(days=1),
        )
    )

    db_connection.execute(
        Website.__table__.insert().values(
            id=website_id,
            project_id=project_id,
            website_name="Service Test Website",
            base_url="https://example.com/",
            normalized_origin="https://example.com",
            environment="DEVELOPMENT",
            status="active",
            verification_status="verified",
            created_by=user_id,
        )
    )

    db_connection.execute(
        WebsiteAuthorization.__table__.insert().values(
            id=authorization_id,
            project_id=project_id,
            website_id=website_id,
            authorization_method="synthetic_test",
            authorized_scope={
                "authorized_origins": ["https://example.com"],
            },
            allowed_operations=["read"],
            evidence_reference="synthetic-test-evidence",
            authorization_status="verified",
            verified_by=user_id,
            created_at=NOW - timedelta(hours=2),
            verified_at=NOW - timedelta(hours=1),
            expires_at=NOW + timedelta(days=3),
        )
    )

    for version, pages in (
        (1, 50),
        (2, 101),
    ):
        db_connection.execute(
            WebsiteConfiguration.__table__.insert().values(
                id=uuid4(),
                project_id=project_id,
                website_id=website_id,
                configuration_version=version,
                crawl_max_pages=pages,
                crawl_max_depth=2,
                request_timeout_seconds=15,
                requests_per_second=Decimal("0.5"),
                respect_robots_txt=True,
                allowed_resource_origins=["https://example.com"],
                execution_mode="read_only",
                configuration_data={},
                created_by=user_id,
            )
        )

    return CrawlEligibilityRequest(
        actor=ActorReference(user_id),
        scope=WebsiteScope(
            project_id,
            website_id,
        ),
        authorization_id=authorization_id,
        configuration_version=1,
        target_url="https://example.com/",
    )


@pytest.fixture
def settings() -> MagicMock:
    mock = MagicMock()
    mock.agent_execution_mode = "read_only"
    mock.respect_robots_txt = True
    mock.crawl_max_pages = 100
    mock.crawl_max_depth = 3
    mock.crawl_timeout_seconds = 30
    mock.crawl_requests_per_second = 1.0

    return mock


@pytest.fixture
def service(
    db_connection: Connection,
    request_data: CrawlEligibilityRequest,
    settings: MagicMock,
) -> CrawlEligibilityService:
    def factory() -> SqlAlchemyUnitOfWork:
        return SqlAlchemyUnitOfWork(
            lambda: Session(
                bind=db_connection,
                join_transaction_mode="create_savepoint",
                autoflush=False,
                expire_on_commit=False,
                close_resets_only=False,
            )
        )

    return CrawlEligibilityService(
        factory,
        settings,
        verify_authenticated_actor=(lambda actor: actor == request_data.actor),
        clock=lambda: NOW,
    )


def test_postgresql_eligible_crawl(
    service: CrawlEligibilityService,
    request_data: CrawlEligibilityRequest,
) -> None:
    result = service.evaluate(request_data)

    assert result.policy_decision.allowed
    assert result.prerequisites.scope == request_data.scope
    assert result.prerequisites.role is UserRole.SEO_ENGINEER

    assert result.prerequisites.normalized_url == "https://example.com/"

    assert result.prerequisites.limits.max_pages == 50


def test_postgresql_unauthenticated_actor_denied(
    service: CrawlEligibilityService,
    request_data: CrawlEligibilityRequest,
) -> None:
    request = replace(
        request_data,
        actor=ActorReference(uuid4()),
    )

    with pytest.raises(CrawlEligibilityDeniedError):
        service.evaluate(request)


def test_postgresql_cross_project_denied(
    service: CrawlEligibilityService,
    request_data: CrawlEligibilityRequest,
) -> None:
    request = replace(
        request_data,
        scope=WebsiteScope(
            uuid4(),
            request_data.scope.website_id,
        ),
    )

    with pytest.raises(ProjectAccessDeniedError):
        service.evaluate(request)


def test_postgresql_cross_website_denied(
    service: CrawlEligibilityService,
    request_data: CrawlEligibilityRequest,
) -> None:
    request = replace(
        request_data,
        scope=WebsiteScope(
            request_data.scope.project_id,
            uuid4(),
        ),
    )

    with pytest.raises(WebsiteAccessDeniedError):
        service.evaluate(request)


def test_postgresql_expired_membership_denied(
    db_connection: Connection,
    service: CrawlEligibilityService,
    request_data: CrawlEligibilityRequest,
) -> None:
    table = ProjectMember.__table__

    db_connection.execute(
        table.update()
        .where(
            table.c.project_id == request_data.scope.project_id,
            table.c.user_id == request_data.actor.user_id,
        )
        .values(expires_at=NOW)
    )

    with pytest.raises(MembershipDeniedError):
        service.evaluate(request_data)


def test_postgresql_revoked_authorization_denied(
    db_connection: Connection,
    service: CrawlEligibilityService,
    request_data: CrawlEligibilityRequest,
) -> None:
    table = WebsiteAuthorization.__table__

    db_connection.execute(
        table.update()
        .where(table.c.id == request_data.authorization_id)
        .values(
            authorization_status="revoked",
            revoked_at=NOW,
        )
    )

    with pytest.raises(WebsiteAuthorizationDeniedError):
        service.evaluate(request_data)


def test_postgresql_outside_origin_denied(
    service: CrawlEligibilityService,
    request_data: CrawlEligibilityRequest,
) -> None:
    request = replace(
        request_data,
        target_url="https://outside.example.com/",
    )

    with pytest.raises(WebsiteAuthorizationDeniedError):
        service.evaluate(request)


def test_postgresql_missing_configuration_denied(
    service: CrawlEligibilityService,
    request_data: CrawlEligibilityRequest,
) -> None:
    request = replace(
        request_data,
        configuration_version=999,
    )

    with pytest.raises(InvalidCrawlConfigurationError):
        service.evaluate(request)


def test_postgresql_excessive_crawl_limit_denied(
    service: CrawlEligibilityService,
    request_data: CrawlEligibilityRequest,
) -> None:
    request = replace(
        request_data,
        configuration_version=2,
    )

    with pytest.raises(CrawlLimitExceededError):
        service.evaluate(request)
