"""Verify website repository mapping and scope enforcement."""

from types import SimpleNamespace
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from sqlalchemy.orm import Session

from app.domain.exceptions import InvalidIdentifierError, ScopeMismatchError
from app.domain.scope import WebsiteScope
from app.domain.website import (
    WebsiteEnvironment,
    WebsiteStatus,
    WebsiteVerificationStatus,
)
from app.repositories.website_repository import SqlAlchemyWebsiteRepository

pytestmark = pytest.mark.unit


@pytest.fixture
def session() -> MagicMock:
    return MagicMock(spec=Session)


@pytest.fixture
def website_row() -> SimpleNamespace:
    return SimpleNamespace(
        id=uuid4(),
        project_id=uuid4(),
        website_name="SEO Test Website",
        base_url="https://example.com/",
        normalized_origin="https://example.com",
        environment="STAGING",
        status="inactive",
        verification_status="pending",
    )


def test_website_mapping(session, website_row) -> None:
    session.execute.return_value.one_or_none.return_value = website_row

    scope = WebsiteScope(website_row.project_id, website_row.id)

    result = SqlAlchemyWebsiteRepository(session).get_by_scope(scope)

    assert result is not None
    assert result.scope == scope
    assert result.website_name == website_row.website_name
    assert result.base_url == website_row.base_url
    assert result.normalized_origin == website_row.normalized_origin
    assert result.environment is WebsiteEnvironment.STAGING
    assert result.status is WebsiteStatus.INACTIVE
    assert result.verification_status is WebsiteVerificationStatus.PENDING

    statement = session.execute.call_args.args[0]
    parameters = statement.compile().params.values()

    assert scope.project_id in parameters
    assert scope.website_id in parameters

    session.commit.assert_not_called()
    session.flush.assert_not_called()


def test_missing_website(session) -> None:
    session.execute.return_value.one_or_none.return_value = None

    result = SqlAlchemyWebsiteRepository(session).get_by_scope(WebsiteScope(uuid4(), uuid4()))

    assert result is None


@pytest.mark.parametrize(
    "field",
    ["environment", "status", "verification_status"],
)
def test_invalid_persisted_enum_rejected(session, website_row, field) -> None:
    setattr(website_row, field, "invalid_value")

    session.execute.return_value.one_or_none.return_value = website_row

    scope = WebsiteScope(website_row.project_id, website_row.id)

    with pytest.raises(ValueError):
        SqlAlchemyWebsiteRepository(session).get_by_scope(scope)


def test_invalid_website_scope(session) -> None:
    with pytest.raises(InvalidIdentifierError):
        SqlAlchemyWebsiteRepository(session).get_by_scope(uuid4())

    session.execute.assert_not_called()


def test_mismatched_database_scope_rejected(session, website_row) -> None:
    session.execute.return_value.one_or_none.return_value = website_row

    scope = WebsiteScope(uuid4(), website_row.id)

    with pytest.raises(ScopeMismatchError):
        SqlAlchemyWebsiteRepository(session).get_by_scope(scope)
