"""Verify identity, project and membership model contracts."""

from uuid import uuid4

import pytest
from sqlalchemy import CheckConstraint, UniqueConstraint
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from app.models import Project, ProjectMember, User


@pytest.mark.unit
def test_create_user() -> None:
    user = User(
        full_name="Example User",
        email="user@example.com",
        status="PENDING",
        password_hash=None,
    )

    assert user.full_name == "Example User"
    assert user.email == "user@example.com"
    assert user.status == "PENDING"


@pytest.mark.unit
def test_user_default_status() -> None:
    assert User.__table__.c.status.default.arg == "PENDING"


@pytest.mark.unit
def test_user_authentication_fields() -> None:
    table = User.__table__

    assert table.c.password_hash.nullable
    assert table.c.authentication_subject.nullable
    assert table.c.last_login_at.nullable


@pytest.mark.unit
def test_user_email_uniqueness() -> None:
    assert any(
        isinstance(item, UniqueConstraint) and list(item.columns.keys()) == ["email"]
        for item in User.__table__.constraints
    )


@pytest.mark.unit
def test_create_project() -> None:
    owner_id = uuid4()

    project = Project(
        project_name="Technical SEO Automation",
        description="Authorized website technical analysis",
        owner_user_id=owner_id,
        status="ACTIVE",
    )

    assert project.owner_user_id == owner_id
    assert project.project_name == "Technical SEO Automation"


@pytest.mark.unit
def test_project_owner_foreign_key() -> None:
    column = Project.__table__.c.owner_user_id

    assert not column.nullable

    assert any(item.target_fullname == "users.id" for item in column.foreign_keys)


@pytest.mark.unit
def test_create_project_membership() -> None:
    role_id = uuid4()

    membership = ProjectMember(
        project_id=uuid4(),
        user_id=uuid4(),
        role_id=role_id,
        status="ACTIVE",
        granted_by=uuid4(),
    )

    assert membership.role_id == role_id
    assert membership.status == "ACTIVE"


@pytest.mark.unit
def test_membership_table_name() -> None:
    assert ProjectMember.__tablename__ == "project_memberships"


@pytest.mark.unit
def test_membership_role_foreign_key() -> None:
    assert any(
        item.target_fullname == "roles.id"
        for item in ProjectMember.__table__.c.role_id.foreign_keys
    )


@pytest.mark.unit
def test_membership_granted_by_foreign_key() -> None:
    assert any(
        item.target_fullname == "users.id"
        for item in ProjectMember.__table__.c.granted_by.foreign_keys
    )


@pytest.mark.unit
def test_membership_uniqueness() -> None:
    assert any(
        isinstance(item, UniqueConstraint)
        and list(item.columns.keys()) == ["project_id", "user_id"]
        for item in ProjectMember.__table__.constraints
    )


@pytest.mark.unit
def test_membership_optional_dates() -> None:
    table = ProjectMember.__table__

    assert table.c.expires_at.nullable
    assert table.c.revoked_at.nullable
    assert not table.c.granted_at.nullable


@pytest.mark.unit
@pytest.mark.parametrize(
    "expression",
    [
        "expires_at > granted_at",
        "revoked_at >= granted_at",
    ],
)
def test_membership_date_constraints(expression: str) -> None:
    assert any(
        isinstance(item, CheckConstraint) and expression in str(item.sqltext)
        for item in ProjectMember.__table__.constraints
    )


@pytest.mark.unit
def test_postgresql_membership_schema() -> None:
    ddl = str(CreateTable(ProjectMember.__table__).compile(dialect=postgresql.dialect()))

    assert "project_memberships" in ddl
    assert "FOREIGN KEY" in ddl
    assert "UNIQUE" in ddl
    assert "CHECK" in ddl
