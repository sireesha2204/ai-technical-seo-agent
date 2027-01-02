"""Website authorization repository security tests."""

from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import MagicMock
from uuid import UUID, uuid4

import pytest
from sqlalchemy.orm import Session

from app.core.security.models import OperationType
from app.domain.exceptions import InvalidIdentifierError, ScopeMismatchError
from app.domain.scope import WebsiteScope
from app.domain.website_authorization import InvalidAuthorizationError
from app.repositories.website_authorization_repository import (
    SqlAlchemyWebsiteAuthorizationRepository,
)

pytestmark = pytest.mark.unit


@pytest.fixture
def scope() -> WebsiteScope:
    return WebsiteScope(uuid4(), uuid4())


@pytest.fixture
def record(scope: WebsiteScope) -> SimpleNamespace:
    now = datetime.now(UTC)

    return SimpleNamespace(
        id=uuid4(),
        project_id=scope.project_id,
        website_id=scope.website_id,
        authorization_status="verified",
        authorized_scope={"authorized_origins": ["https://example.com"]},
        allowed_operations=["read", "analyze"],
        evidence_reference="synthetic-evidence",
        created_at=now - timedelta(hours=2),
        verified_at=now - timedelta(hours=1),
        expires_at=now + timedelta(hours=1),
        revoked_at=None,
    )


@pytest.fixture
def session(record: SimpleNamespace) -> MagicMock:
    mock = MagicMock(spec=Session)
    mock.execute.return_value.one_or_none.return_value = record
    return mock


def test_authorization_mapping(
    scope: WebsiteScope,
    record: SimpleNamespace,
    session: MagicMock,
) -> None:
    repository = SqlAlchemyWebsiteAuthorizationRepository(session)

    result = repository.get_by_id(scope, record.id)

    assert result is not None
    assert result.authorization_id == record.id
    assert result.scope == scope
    assert result.status == "verified"
    assert result.authorized_origins == frozenset({"https://example.com"})
    assert result.allowed_operations == frozenset({OperationType.READ, OperationType.ANALYZE})
    assert result.evidence_reference == record.evidence_reference
    assert result.expires_at == record.expires_at

    statement = session.execute.call_args.args[0]
    parameters = statement.compile().params

    assert record.id in parameters.values()
    assert scope.project_id in parameters.values()
    assert scope.website_id in parameters.values()

    session.commit.assert_not_called()
    session.flush.assert_not_called()


def test_missing_authorization(
    scope: WebsiteScope,
    session: MagicMock,
) -> None:
    session.execute.return_value.one_or_none.return_value = None

    repository = SqlAlchemyWebsiteAuthorizationRepository(session)

    assert repository.get_by_id(scope, uuid4()) is None


@pytest.mark.parametrize(
    "field",
    ["project_id", "website_id", "id"],
)
def test_scope_mismatch_rejected(
    field: str,
    scope: WebsiteScope,
    record: SimpleNamespace,
    session: MagicMock,
) -> None:
    authorization_id = record.id
    setattr(record, field, uuid4())

    repository = SqlAlchemyWebsiteAuthorizationRepository(session)

    with pytest.raises(ScopeMismatchError):
        repository.get_by_id(scope, authorization_id)


@pytest.mark.parametrize(
    "invalid_scope",
    [
        {},
        {"authorized_origins": "https://example.com"},
        {"authorized_origins": [123]},
        {
            "authorized_origins": ["https://example.com"],
            "unexpected_restriction": True,
        },
        {"authorized_origins": ["https://example.com/private"]},
    ],
)
def test_invalid_scope_format_rejected(
    invalid_scope: dict[str, object],
    scope: WebsiteScope,
    record: SimpleNamespace,
    session: MagicMock,
) -> None:
    record.authorized_scope = invalid_scope

    repository = SqlAlchemyWebsiteAuthorizationRepository(session)

    with pytest.raises(InvalidAuthorizationError):
        repository.get_by_id(scope, record.id)


@pytest.mark.parametrize(
    "operations",
    [
        "read",
        ["unknown_operation"],
        [123],
    ],
)
def test_invalid_operations_rejected(
    operations: object,
    scope: WebsiteScope,
    record: SimpleNamespace,
    session: MagicMock,
) -> None:
    record.allowed_operations = operations

    repository = SqlAlchemyWebsiteAuthorizationRepository(session)

    with pytest.raises(InvalidAuthorizationError):
        repository.get_by_id(scope, record.id)


def test_revocation_preserved(
    scope: WebsiteScope,
    record: SimpleNamespace,
    session: MagicMock,
) -> None:
    record.authorization_status = "revoked"
    record.revoked_at = datetime.now(UTC)

    repository = SqlAlchemyWebsiteAuthorizationRepository(session)

    result = repository.get_by_id(scope, record.id)

    assert result is not None
    assert result.status == "revoked"
    assert result.revoked_at == record.revoked_at


def test_invalid_identifier_rejected(
    scope: WebsiteScope,
    session: MagicMock,
) -> None:
    repository = SqlAlchemyWebsiteAuthorizationRepository(session)

    with pytest.raises(InvalidIdentifierError):
        repository.get_by_id(scope, UUID(int=0))

    session.execute.assert_not_called()
