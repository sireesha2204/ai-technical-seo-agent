"""Verify website repository queries against PostgreSQL."""

from dataclasses import dataclass
from uuid import UUID, uuid4

import pytest
from sqlalchemy.engine import Connection
from sqlalchemy.orm import Session

from app.domain.scope import WebsiteScope
from app.domain.website import WebsiteStatus, WebsiteVerificationStatus
from app.models.project import Project
from app.models.user import User
from app.models.website import Website
from app.repositories.website_repository import SqlAlchemyWebsiteRepository

pytestmark = pytest.mark.integration


@dataclass(frozen=True, slots=True)
class WebsiteTestData:
    project_id: UUID
    other_project_id: UUID
    website_id: UUID


@pytest.fixture
def website_data(db_connection: Connection) -> WebsiteTestData:
    owner_id = uuid4()
    project_id = uuid4()
    other_project_id = uuid4()
    website_id = uuid4()

    db_connection.execute(
        User.__table__.insert().values(
            id=owner_id,
            email=f"website-{owner_id}@example.invalid",
            full_name="Website Repository Test User",
            status="active",
        )
    )

    for identifier in (project_id, other_project_id):
        db_connection.execute(
            Project.__table__.insert().values(
                id=identifier,
                owner_user_id=owner_id,
                project_name=f"Website Test Project {identifier}",
                description="Temporary integration test project",
                status="active",
            )
        )

    db_connection.execute(
        Website.__table__.insert().values(
            id=website_id,
            project_id=project_id,
            website_name="SEO Integration Website",
            base_url="https://example.com/",
            normalized_origin="https://example.com",
            environment="STAGING",
            status="inactive",
            verification_status="pending",
            created_by=owner_id,
        )
    )

    return WebsiteTestData(
        project_id=project_id,
        other_project_id=other_project_id,
        website_id=website_id,
    )


@pytest.fixture
def repository(db_connection: Connection):
    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        yield SqlAlchemyWebsiteRepository(session)


def test_retrieve_scoped_website(website_data, repository) -> None:
    scope = WebsiteScope(
        website_data.project_id,
        website_data.website_id,
    )

    result = repository.get_by_scope(scope)

    assert result is not None
    assert result.scope == scope
    assert result.base_url == "https://example.com/"
    assert result.status is WebsiteStatus.INACTIVE
    assert result.verification_status is WebsiteVerificationStatus.PENDING


def test_cross_project_website_rejected(website_data, repository) -> None:
    scope = WebsiteScope(
        website_data.other_project_id,
        website_data.website_id,
    )

    assert repository.get_by_scope(scope) is None


def test_unknown_website_returns_none(website_data, repository) -> None:
    scope = WebsiteScope(
        website_data.project_id,
        uuid4(),
    )

    assert repository.get_by_scope(scope) is None
