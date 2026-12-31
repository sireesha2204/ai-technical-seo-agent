"""Verify roles and permissions persistence contracts."""

from uuid import uuid4

import pytest
from sqlalchemy import UniqueConstraint
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from app.models import Permission, Role, RolePermission


@pytest.mark.unit
def test_create_role() -> None:
    role = Role(
        role_code="SEO_ENGINEER",
        role_name="SEO Engineer",
        description="Technical SEO analysis role",
        scope_type="PROJECT",
        is_active=False,
    )

    assert role.role_code == "SEO_ENGINEER"
    assert role.is_active is False


@pytest.mark.unit
def test_create_permission() -> None:
    permission = Permission(
        permission_code="WEBSITE_READ",
        description="Read authorized website information",
        resource_type="WEBSITE",
        action_type="READ",
    )

    assert permission.permission_code == "WEBSITE_READ"
    assert permission.action_type == "READ"


@pytest.mark.unit
def test_create_role_permission() -> None:
    role_id = uuid4()
    permission_id = uuid4()

    assignment = RolePermission(
        role_id=role_id,
        permission_id=permission_id,
    )

    assert assignment.role_id == role_id
    assert assignment.permission_id == permission_id


@pytest.mark.unit
def test_role_default_inactive() -> None:
    assert Role.__table__.c.is_active.default.arg is False


@pytest.mark.unit
def test_role_code_uniqueness() -> None:
    assert any(
        isinstance(item, UniqueConstraint) and list(item.columns.keys()) == ["role_code"]
        for item in Role.__table__.constraints
    )


@pytest.mark.unit
def test_permission_code_uniqueness() -> None:
    assert any(
        isinstance(item, UniqueConstraint) and list(item.columns.keys()) == ["permission_code"]
        for item in Permission.__table__.constraints
    )


@pytest.mark.unit
def test_role_permission_primary_key() -> None:
    assert list(RolePermission.__table__.primary_key.columns.keys()) == ["role_id", "permission_id"]


@pytest.mark.unit
def test_role_permission_foreign_keys() -> None:
    targets = {item.target_fullname for item in RolePermission.__table__.foreign_keys}

    assert targets == {
        "roles.id",
        "permissions.id",
    }


@pytest.mark.unit
def test_postgresql_role_schema() -> None:
    ddl = str(CreateTable(Role.__table__).compile(dialect=postgresql.dialect()))

    assert "roles" in ddl
    assert "UNIQUE" in ddl
    assert "BOOLEAN" in ddl


@pytest.mark.unit
def test_postgresql_permission_schema() -> None:
    ddl = str(CreateTable(Permission.__table__).compile(dialect=postgresql.dialect()))

    assert "permissions" in ddl
    assert "UNIQUE" in ddl


@pytest.mark.unit
def test_postgresql_role_permission_schema() -> None:
    ddl = str(CreateTable(RolePermission.__table__).compile(dialect=postgresql.dialect()))

    assert "PRIMARY KEY" in ddl
    assert "FOREIGN KEY" in ddl
