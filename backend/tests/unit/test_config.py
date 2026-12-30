import pytest
from pydantic import ValidationError

from app.core.config import AppSettings


def test_default_configuration() -> None:
    settings = AppSettings(_env_file=None)

    assert settings.agent_execution_mode == "read_only"
    assert settings.require_human_approval is True
    assert settings.allow_production_changes is False
    assert settings.respect_robots_txt is True


def test_production_changes_rejected() -> None:
    with pytest.raises(ValidationError):
        AppSettings(
            _env_file=None,
            allow_production_changes=True,
        )


def test_disabled_approval_rejected() -> None:
    with pytest.raises(ValidationError):
        AppSettings(
            _env_file=None,
            require_human_approval=False,
        )


def test_disabled_robots_compliance_rejected() -> None:
    with pytest.raises(ValidationError):
        AppSettings(
            _env_file=None,
            respect_robots_txt=False,
        )


def test_invalid_crawl_limit_rejected() -> None:
    with pytest.raises(ValidationError):
        AppSettings(
            _env_file=None,
            crawl_max_pages=0,
        )


def test_invalid_request_rate_rejected() -> None:
    with pytest.raises(ValidationError):
        AppSettings(
            _env_file=None,
            crawl_requests_per_second=10,
        )


def test_production_debug_rejected() -> None:
    with pytest.raises(ValidationError):
        AppSettings(
            _env_file=None,
            app_env="production",
            app_debug=True,
        )
