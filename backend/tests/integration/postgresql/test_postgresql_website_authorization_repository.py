"""PostgreSQL website authorization repository tests."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from sqlalchemy.engine import Connection
from sqlalchemy.orm import Session

from app.core.security.models import OperationType
from app.domain.scope import WebsiteScope
from app.domain.website_authorization import InvalidAuthorizationError
from app.models.project import Project
from app.models.user import User
from app.models.website import Website
from app.models.website_access import WebsiteAuthorization
from app.repositories.website_authorization_repository import (
    SqlAlchemyWebsiteAuthorizationRepository,
)

pytestmark = pytest.mark.integration


@pytest.fixture
def authorization_record(
    db_connection: Connection,
) -> dict:
    user_id = uuid4()
    project_id = uuid4()
    website_id = uuid4()
    authorization_id = uuid4()

    now = datetime.now(UTC)

    db_connection.execute(
        User.__table__.insert().values(
            id=user_id,
            email=f"authorization-{user_id}@example.invalid",
            full_name="Authorization Test User",
            status="active",
        )
    )

    db_connection.execute(
        Project.__table__.insert().values(
            id=project_id,
            project_name="Authorization Repository Test",
            description="PostgreSQL integration test",
            owner_user_id=user_id,
            status="active",
        )
    )

    db_connection.execute(
        Website.__table__.insert().values(
            id=website_id,
            project_id=project_id,
            website_name="Authorization Test Website",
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
            authorization_method="manual",
            authorized_scope={
                "authorized_origins": ["https://example.com"],
            },
            allowed_operations=["read", "analyze"],
            evidence_reference="synthetic-test-evidence",
            authorization_status="verified",
            verified_by=user_id,
            created_at=now - timedelta(hours=2),
            verified_at=now - timedelta(hours=1),
            expires_at=now + timedelta(hours=1),
        )
    )

    return {
        "authorization_id": authorization_id,
        "project_id": project_id,
        "website_id": website_id,
        "scope": WebsiteScope(project_id, website_id),
        "now": now,
    }


def test_retrieve_website_authorization(
    db_connection: Connection,
    authorization_record: dict,
) -> None:
    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyWebsiteAuthorizationRepository(session)

        result = repository.get_by_id(
            authorization_record["scope"],
            authorization_record["authorization_id"],
        )

        assert result is not None
        assert result.status == "verified"
        assert result.scope == authorization_record["scope"]
        assert result.authorized_origins == frozenset({"https://example.com"})
        assert result.allowed_operations == frozenset({OperationType.READ, OperationType.ANALYZE})


def test_cross_project_authorization_lookup(
    db_connection: Connection,
    authorization_record: dict,
) -> None:
    wrong_scope = WebsiteScope(
        uuid4(),
        authorization_record["website_id"],
    )

    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyWebsiteAuthorizationRepository(session)

        assert (
            repository.get_by_id(
                wrong_scope,
                authorization_record["authorization_id"],
            )
            is None
        )


def test_cross_website_authorization_lookup(
    db_connection: Connection,
    authorization_record: dict,
) -> None:
    wrong_scope = WebsiteScope(
        authorization_record["project_id"],
        uuid4(),
    )

    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyWebsiteAuthorizationRepository(session)

        assert (
            repository.get_by_id(
                wrong_scope,
                authorization_record["authorization_id"],
            )
            is None
        )


def test_unknown_authorization_lookup(
    db_connection: Connection,
    authorization_record: dict,
) -> None:
    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyWebsiteAuthorizationRepository(session)

        assert (
            repository.get_by_id(
                authorization_record["scope"],
                uuid4(),
            )
            is None
        )


def test_malformed_authorization_rejected(
    db_connection: Connection,
    authorization_record: dict,
) -> None:
    table = WebsiteAuthorization.__table__

    db_connection.execute(
        table.update()
        .where(table.c.id == authorization_record["authorization_id"])
        .values(
            authorized_scope={
                "authorized_origins": "*",
            }
        )
    )

    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyWebsiteAuthorizationRepository(session)

        with pytest.raises(InvalidAuthorizationError):
            repository.get_by_id(
                authorization_record["scope"],
                authorization_record["authorization_id"],
            )


def test_revoked_authorization_preserved(
    db_connection: Connection,
    authorization_record: dict,
) -> None:
    table = WebsiteAuthorization.__table__

    db_connection.execute(
        table.update()
        .where(table.c.id == authorization_record["authorization_id"])
        .values(
            authorization_status="revoked",
            revoked_at=authorization_record["now"],
        )
    )

    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyWebsiteAuthorizationRepository(session)

        result = repository.get_by_id(
            authorization_record["scope"],
            authorization_record["authorization_id"],
        )

        assert result is not None
        assert result.status == "revoked"
        assert result.revoked_at == authorization_record["now"]
