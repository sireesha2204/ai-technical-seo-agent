"""Read-only website crawl configuration contracts."""

from decimal import Decimal
from typing import Annotated, Literal

from pydantic import AfterValidator, Field, field_validator

from app.core.security.url_validator import URLValidator
from app.schemas.common import NonZeroUUID, PositiveVersion, ResponseSchema
from app.schemas.website import WebsiteBaseURL, WebsitePath


def require_robots_txt(value: bool) -> bool:
    if value is not True:
        raise ValueError("Respecting robots.txt is mandatory.")

    return value


def validate_resource_origin(value: str) -> str:
    target = URLValidator().validate(value)
    expected = f"{target.scheme}://{target.hostname}"

    if value != expected:
        raise ValueError("A canonical resource origin is required.")

    return value


ResourceOrigin = Annotated[
    WebsiteBaseURL,
    AfterValidator(validate_resource_origin),
]

CrawlMaxPages = Annotated[int, Field(strict=True, ge=1, le=1000)]

CrawlMaxDepth = Annotated[int, Field(strict=True, ge=0, le=10)]

RequestTimeoutSeconds = Annotated[
    int,
    Field(strict=True, ge=1, le=120),
]

RequestsPerSecond = Annotated[
    Decimal,
    Field(
        strict=True,
        gt=0,
        le=1,
        allow_inf_nan=False,
    ),
]

MandatoryRobotsTxt = Annotated[
    bool,
    Field(strict=True),
    AfterValidator(require_robots_txt),
]


class WebsiteConfigurationPath(WebsitePath):
    """Identify an exact scoped configuration version."""

    configuration_version: PositiveVersion


class CrawlConfigurationResponse(ResponseSchema):
    """Validated metadata for a read-only crawl configuration."""

    project_id: NonZeroUUID
    website_id: NonZeroUUID
    configuration_version: PositiveVersion

    crawl_max_pages: CrawlMaxPages
    crawl_max_depth: CrawlMaxDepth
    request_timeout_seconds: RequestTimeoutSeconds
    requests_per_second: RequestsPerSecond

    respect_robots_txt: MandatoryRobotsTxt
    allowed_resource_origins: tuple[ResourceOrigin, ...]

    execution_mode: Literal["read_only"]

    @field_validator("allowed_resource_origins")
    @classmethod
    def require_unique_origins(
        cls,
        value: tuple[str, ...],
    ) -> tuple[str, ...]:
        if len(value) != len(set(value)):
            raise ValueError("Duplicate resource origins are not allowed.")

        return value
