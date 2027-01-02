"""Website configuration repository unit tests."""

from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from sqlalchemy.orm import Session

from app.domain.exceptions import ScopeMismatchError
from app.domain.scope import WebsiteScope
from app.repositories.website_configuration_repository import (
    InvalidStoredConfigurationError,
    SqlAlchemyWebsiteConfigurationRepository,
)

pytestmark = pytest.mark.unit


@pytest.fixture
def scope() -> WebsiteScope:
    return WebsiteScope(uuid4(), uuid4())


@pytest.fixture
def record(scope: WebsiteScope) -> SimpleNamespace:
    return SimpleNamespace(
        project_id=scope.project_id,
        website_id=scope.website_id,
        configuration_version=1,
        crawl_max_pages=100,
        crawl_max_depth=5,
        request_timeout_seconds=15,
        requests_per_second=Decimal("2.0"),
        respect_robots_txt=True,
        allowed_resource_origins=["https://example.com"],
        execution_mode="read_only",
        configuration_data={},
    )


@pytest.fixture
def session(record: SimpleNamespace) -> MagicMock:
    mock = MagicMock(spec=Session)
    mock.execute.return_value.one_or_none.return_value = record
    return mock


def test_configuration_mapping(
    scope: WebsiteScope,
    session: MagicMock,
) -> None:
    repository = SqlAlchemyWebsiteConfigurationRepository(session)

    result = repository.get_by_version(scope, 1)

    assert result is not None
    assert result.scope == scope
    assert result.configuration_version == 1
    assert result.limits.max_pages == 100
    assert result.limits.max_depth == 5
    assert result.limits.request_timeout_seconds == 15
    assert result.limits.requests_per_second == Decimal("2.0")
    assert result.respect_robots_txt is True
    assert result.allowed_resource_origins == frozenset({"https://example.com"})

    statement = session.execute.call_args.args[0]
    parameters = statement.compile().params

    assert scope.project_id in parameters.values()
    assert scope.website_id in parameters.values()
    assert 1 in parameters.values()

    session.commit.assert_not_called()
    session.flush.assert_not_called()


def test_missing_configuration(
    scope: WebsiteScope,
    session: MagicMock,
) -> None:
    session.execute.return_value.one_or_none.return_value = None

    repository = SqlAlchemyWebsiteConfigurationRepository(session)

    assert repository.get_by_version(scope, 1) is None


@pytest.mark.parametrize(
    "version",
    [0, -1, True, "1", 2147483648],
)
def test_invalid_version_rejected(
    version: object,
    scope: WebsiteScope,
    session: MagicMock,
) -> None:
    repository = SqlAlchemyWebsiteConfigurationRepository(session)

    with pytest.raises(InvalidStoredConfigurationError):
        repository.get_by_version(scope, version)

    session.execute.assert_not_called()


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("project_id", uuid4()),
        ("website_id", uuid4()),
        ("configuration_version", 2),
    ],
)
def test_scope_mismatch_rejected(
    field: str,
    value: object,
    scope: WebsiteScope,
    record: SimpleNamespace,
    session: MagicMock,
) -> None:
    setattr(record, field, value)

    repository = SqlAlchemyWebsiteConfigurationRepository(session)

    with pytest.raises(ScopeMismatchError):
        repository.get_by_version(scope, 1)


@pytest.mark.parametrize(
    "mode",
    ["modify", "autonomous", "unknown"],
)
def test_unsupported_execution_mode_rejected(
    mode: str,
    scope: WebsiteScope,
    record: SimpleNamespace,
    session: MagicMock,
) -> None:
    record.execution_mode = mode

    repository = SqlAlchemyWebsiteConfigurationRepository(session)

    with pytest.raises(InvalidStoredConfigurationError):
        repository.get_by_version(scope, 1)


def test_robots_bypass_rejected(
    scope: WebsiteScope,
    record: SimpleNamespace,
    session: MagicMock,
) -> None:
    record.respect_robots_txt = False

    repository = SqlAlchemyWebsiteConfigurationRepository(session)

    with pytest.raises(InvalidStoredConfigurationError):
        repository.get_by_version(scope, 1)


@pytest.mark.parametrize(
    "origins",
    ["*", [123], None],
)
def test_invalid_resource_origins_rejected(
    origins: object,
    scope: WebsiteScope,
    record: SimpleNamespace,
    session: MagicMock,
) -> None:
    record.allowed_resource_origins = origins

    repository = SqlAlchemyWebsiteConfigurationRepository(session)

    with pytest.raises(InvalidStoredConfigurationError):
        repository.get_by_version(scope, 1)


def test_additional_configuration_rejected(
    scope: WebsiteScope,
    record: SimpleNamespace,
    session: MagicMock,
) -> None:
    record.configuration_data = {
        "override_security": True,
    }

    repository = SqlAlchemyWebsiteConfigurationRepository(session)

    with pytest.raises(InvalidStoredConfigurationError):
        repository.get_by_version(scope, 1)
