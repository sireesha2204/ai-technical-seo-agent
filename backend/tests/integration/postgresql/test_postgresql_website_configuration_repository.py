"""PostgreSQL website configuration repository tests."""

from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy.engine import Connection
from sqlalchemy.orm import Session

from app.domain.scope import WebsiteScope
from app.models.project import Project
from app.models.user import User
from app.models.website import Website
from app.models.website_access import WebsiteConfiguration
from app.repositories.website_configuration_repository import (
    InvalidStoredConfigurationError,
    SqlAlchemyWebsiteConfigurationRepository,
)

pytestmark = pytest.mark.integration


@pytest.fixture
def configuration_scope(
    db_connection: Connection,
) -> WebsiteScope:
    user_id = uuid4()
    project_id = uuid4()
    website_id = uuid4()

    db_connection.execute(
        User.__table__.insert().values(
            id=user_id,
            email=f"config-{user_id}@example.invalid",
            full_name="Configuration Test User",
            status="active",
        )
    )

    db_connection.execute(
        Project.__table__.insert().values(
            id=project_id,
            project_name="Configuration Test Project",
            description="PostgreSQL integration test",
            owner_user_id=user_id,
            status="active",
        )
    )

    db_connection.execute(
        Website.__table__.insert().values(
            id=website_id,
            project_id=project_id,
            website_name="Configuration Test Website",
            base_url="https://example.com/",
            normalized_origin="https://example.com",
            environment="DEVELOPMENT",
            status="active",
            verification_status="verified",
            created_by=user_id,
        )
    )

    for version, max_pages, mode, additional in (
        (1, 100, "read_only", {}),
        (2, 200, "read_only", {}),
        (3, 100, "modify", {}),
        (4, 100, "read_only", {"override_security": True}),
    ):
        db_connection.execute(
            WebsiteConfiguration.__table__.insert().values(
                id=uuid4(),
                project_id=project_id,
                website_id=website_id,
                configuration_version=version,
                crawl_max_pages=max_pages,
                crawl_max_depth=5,
                request_timeout_seconds=15,
                requests_per_second=Decimal("2.0"),
                respect_robots_txt=True,
                allowed_resource_origins=["https://example.com"],
                execution_mode=mode,
                configuration_data=additional,
                created_by=user_id,
            )
        )

    return WebsiteScope(project_id, website_id)


def test_retrieve_configuration(
    db_connection: Connection,
    configuration_scope: WebsiteScope,
) -> None:
    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyWebsiteConfigurationRepository(session)

        result = repository.get_by_version(
            configuration_scope,
            1,
        )

        assert result is not None
        assert result.scope == configuration_scope
        assert result.configuration_version == 1
        assert result.limits.max_pages == 100
        assert result.limits.max_depth == 5
        assert result.limits.requests_per_second == Decimal("2.0")
        assert result.respect_robots_txt is True


def test_exact_configuration_version(
    db_connection: Connection,
    configuration_scope: WebsiteScope,
) -> None:
    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyWebsiteConfigurationRepository(session)

        first = repository.get_by_version(configuration_scope, 1)

        second = repository.get_by_version(configuration_scope, 2)

        assert first is not None
        assert second is not None

        assert first.configuration_version == 1
        assert second.configuration_version == 2

        assert first.limits.max_pages == 100
        assert second.limits.max_pages == 200


def test_unknown_configuration_version(
    db_connection: Connection,
    configuration_scope: WebsiteScope,
) -> None:
    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyWebsiteConfigurationRepository(session)

        assert (
            repository.get_by_version(
                configuration_scope,
                999,
            )
            is None
        )


def test_cross_project_configuration_lookup(
    db_connection: Connection,
    configuration_scope: WebsiteScope,
) -> None:
    wrong_scope = WebsiteScope(
        uuid4(),
        configuration_scope.website_id,
    )

    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyWebsiteConfigurationRepository(session)

        assert (
            repository.get_by_version(
                wrong_scope,
                1,
            )
            is None
        )


def test_cross_website_configuration_lookup(
    db_connection: Connection,
    configuration_scope: WebsiteScope,
) -> None:
    wrong_scope = WebsiteScope(
        configuration_scope.project_id,
        uuid4(),
    )

    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyWebsiteConfigurationRepository(session)

        assert (
            repository.get_by_version(
                wrong_scope,
                1,
            )
            is None
        )


def test_non_read_only_configuration_rejected(
    db_connection: Connection,
    configuration_scope: WebsiteScope,
) -> None:
    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyWebsiteConfigurationRepository(session)

        with pytest.raises(
            InvalidStoredConfigurationError,
            match="Unsupported execution mode",
        ):
            repository.get_by_version(
                configuration_scope,
                3,
            )


def test_unsupported_configuration_data_rejected(
    db_connection: Connection,
    configuration_scope: WebsiteScope,
) -> None:
    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyWebsiteConfigurationRepository(session)

        with pytest.raises(
            InvalidStoredConfigurationError,
            match="Unsupported additional configuration",
        ):
            repository.get_by_version(
                configuration_scope,
                4,
            )
