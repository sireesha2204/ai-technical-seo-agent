from unittest.mock import patch

import pytest
from pydantic import SecretStr

from app.core.config import AppSettings
from app.infrastructure.database.engine import (
    DatabaseConfigurationError,
    get_engine,
)


@pytest.fixture(autouse=True)
def clear_engine_cache():
    get_engine.cache_clear()
    yield
    get_engine.cache_clear()


def test_missing_database_url():
    settings = AppSettings(
        _env_file=None,
        database_url=SecretStr(""),
    )

    with (
        patch(
            "app.infrastructure.database.engine.get_settings",
            return_value=settings,
        ),
        pytest.raises(DatabaseConfigurationError),
    ):
        get_engine()


def test_invalid_database_url():
    settings = AppSettings(
        _env_file=None,
        database_url=SecretStr("invalid-url"),
    )

    with (
        patch(
            "app.infrastructure.database.engine.get_settings",
            return_value=settings,
        ),
        pytest.raises(DatabaseConfigurationError),
    ):
        get_engine()


def test_unsupported_database_driver():
    settings = AppSettings(
        _env_file=None,
        database_url=SecretStr("sqlite:///:memory:"),
    )

    with (
        patch(
            "app.infrastructure.database.engine.get_settings",
            return_value=settings,
        ),
        pytest.raises(DatabaseConfigurationError),
    ):
        get_engine()


def test_valid_engine_configuration():
    settings = AppSettings(
        _env_file=None,
        database_url=SecretStr("postgresql+psycopg://test_user@localhost/test_db"),
    )

    with (
        patch(
            "app.infrastructure.database.engine.get_settings",
            return_value=settings,
        ),
        patch("app.infrastructure.database.engine.create_engine") as factory,
    ):
        engine = get_engine()

        assert engine is factory.return_value

        options = factory.call_args.kwargs

        assert options["pool_pre_ping"] is True
        assert options["hide_parameters"] is True
        assert options["echo"] is False
        assert options["pool_size"] == 5


def test_engine_is_reused():
    settings = AppSettings(
        _env_file=None,
        database_url=SecretStr("postgresql+psycopg://test_user@localhost/test_db"),
    )

    with (
        patch(
            "app.infrastructure.database.engine.get_settings",
            return_value=settings,
        ),
        patch("app.infrastructure.database.engine.create_engine") as factory,
    ):
        first = get_engine()
        second = get_engine()

        assert first is second
        factory.assert_called_once()
