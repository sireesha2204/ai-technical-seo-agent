"""Test core repository retrieval against PostgreSQL."""

from uuid import UUID, uuid4

import pytest
from sqlalchemy.engine import Connection
from sqlalchemy.orm import Session

from app.domain.project import ProjectStatus
from app.domain.scope import ProjectScope
from app.models.project import Project
from app.models.user import User
from app.repositories.project_repository import SqlAlchemyProjectRepository
from app.repositories.user_repository import SqlAlchemyUserRepository

pytestmark = pytest.mark.integration


def create_user(connection: Connection, status: str = "active") -> UUID:
    user_id = uuid4()

    connection.execute(
        User.__table__.insert().values(
            id=user_id,
            email=f"repository-{user_id}@example.invalid",
            full_name="Repository Test User",
            status=status,
        )
    )

    return user_id


def create_project(
    connection: Connection,
    owner_id: UUID,
    name: str,
) -> UUID:
    project_id = uuid4()

    connection.execute(
        Project.__table__.insert().values(
            id=project_id,
            owner_user_id=owner_id,
            project_name=name,
            description="Repository integration test",
            status="active",
        )
    )

    return project_id


def test_retrieve_user_identity(db_connection: Connection) -> None:
    user_id = create_user(db_connection)

    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyUserRepository(session)

        identity = repository.get_by_id(user_id)

        assert identity is not None
        assert identity.user_id == user_id
        assert identity.status == "active"
        assert repository.get_by_id(uuid4()) is None


def test_retrieve_inactive_identity(db_connection: Connection) -> None:
    user_id = create_user(db_connection, "inactive")

    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        identity = SqlAlchemyUserRepository(session).get_by_id(user_id)

        assert identity is not None
        assert identity.status == "inactive"


def test_retrieve_project_entity(db_connection: Connection) -> None:
    owner_id = create_user(db_connection)
    project_id = create_project(db_connection, owner_id, "Repository SEO Project")

    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyProjectRepository(session)

        result = repository.get_by_scope(ProjectScope(project_id))

        assert result is not None
        assert result.scope.project_id == project_id
        assert result.owner_user_id == owner_id
        assert result.project_name == "Repository SEO Project"
        assert result.status is ProjectStatus.ACTIVE


def test_project_lookup_returns_only_requested_project(
    db_connection: Connection,
) -> None:
    owner_a = create_user(db_connection)
    owner_b = create_user(db_connection)

    project_a = create_project(db_connection, owner_a, "Project A")
    project_b = create_project(db_connection, owner_b, "Project B")

    with Session(
        bind=db_connection,
        join_transaction_mode="create_savepoint",
    ) as session:
        repository = SqlAlchemyProjectRepository(session)

        first = repository.get_by_scope(ProjectScope(project_a))
        second = repository.get_by_scope(ProjectScope(project_b))

        assert first is not None
        assert second is not None
        assert first.owner_user_id == owner_a
        assert second.owner_user_id == owner_b

        assert repository.get_by_scope(ProjectScope(uuid4())) is None
