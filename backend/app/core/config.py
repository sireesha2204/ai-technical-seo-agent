from functools import lru_cache
from pathlib import Path
from typing import Literal, Self

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        hide_input_in_errors=True,
    )

    # Application configuration
    app_name: str = "AI Technical SEO Agent"
    app_version: str = "0.1.0"
    app_env: Literal["development", "test", "staging", "production"] = "development"

    app_debug: bool = False
    app_host: str = "127.0.0.1"
    app_port: int = Field(default=8000, ge=1, le=65535)

    # Logging configuration
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"

    # AI provider configuration
    llm_provider: str = ""
    llm_model: str = ""
    llm_api_key: SecretStr = SecretStr("")

    # Database configuration
    database_url: SecretStr = SecretStr("")

    # Agent safety configuration
    agent_execution_mode: Literal["read_only"] = "read_only"

    require_human_approval: bool = True
    allow_production_changes: bool = False

    # Crawling configuration
    crawl_max_pages: int = Field(default=100, ge=1, le=1000)
    crawl_max_depth: int = Field(default=3, ge=0, le=10)
    crawl_timeout_seconds: int = Field(default=30, ge=1, le=120)

    crawl_requests_per_second: float = Field(default=1.0, gt=0, le=1.0)

    respect_robots_txt: bool = True

    @model_validator(mode="after")
    def validate_safety_settings(self) -> Self:
        if self.allow_production_changes:
            raise ValueError("Production changes are disabled in this release.")

        if not self.require_human_approval:
            raise ValueError("Human approval cannot be disabled.")

        if not self.respect_robots_txt:
            raise ValueError("Robots.txt compliance cannot be disabled.")

        if self.app_env == "production" and self.app_debug:
            raise ValueError("Debug mode is not allowed in production.")

        return self


@lru_cache
def get_settings() -> AppSettings:
    return AppSettings()
