"""Verify database readiness without requiring a live database."""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from pydantic import SecretStr
from sqlalchemy.exc import OperationalError

from app.infrastructure.database import health
from app.infrastructure.database.engine import (
    DatabaseConfigurationError,
)

pytestmark = pytest.mark.unit


@pytest.fixture
def configured_database(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        health,
        "get_settings",
        lambda: SimpleNamespace(database_url=SecretStr("synthetic-test-url")),
    )


def test_database_not_configured(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        health,
        "get_settings",
        lambda: SimpleNamespace(database_url=SecretStr("")),
    )

    assert health.check_database_readiness() == (health.DatabaseReadiness.NOT_CONFIGURED)


def test_database_available(
    monkeypatch: pytest.MonkeyPatch,
    configured_database: None,
) -> None:
    engine = MagicMock()

    connection = engine.connect.return_value.__enter__.return_value

    connection.exec_driver_sql.return_value.scalar_one.return_value = 1

    monkeypatch.setattr(health, "get_engine", lambda: engine)

    assert health.check_database_readiness() == (health.DatabaseReadiness.AVAILABLE)

    connection.exec_driver_sql.assert_any_call("SELECT 1 FROM public.projects LIMIT 1")


def test_database_unavailable(
    monkeypatch: pytest.MonkeyPatch,
    configured_database: None,
) -> None:
    engine = MagicMock()

    engine.connect.side_effect = OperationalError(
        None,
        None,
        RuntimeError("Synthetic connection failure"),
    )

    monkeypatch.setattr(health, "get_engine", lambda: engine)

    assert health.check_database_readiness() == (health.DatabaseReadiness.UNAVAILABLE)


def test_invalid_database_configuration(
    monkeypatch: pytest.MonkeyPatch,
    configured_database: None,
) -> None:
    def fail_engine():
        raise DatabaseConfigurationError("Synthetic invalid configuration.")

    monkeypatch.setattr(health, "get_engine", fail_engine)

    assert health.check_database_readiness() == (health.DatabaseReadiness.UNAVAILABLE)
