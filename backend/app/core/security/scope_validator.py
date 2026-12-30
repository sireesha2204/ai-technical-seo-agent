from dataclasses import dataclass

from app.core.security.url_validator import (
    URLValidationError,
    URLValidator,
)


@dataclass(frozen=True, slots=True)
class WebsiteScope:
    authorized_origins: frozenset[str]


@dataclass(frozen=True, slots=True)
class ScopeDecision:
    allowed: bool
    code: str
    reason: str
    normalized_url: str | None = None


class ScopeValidator:
    """Restrict crawling to explicitly authorized origins."""

    def __init__(self) -> None:
        self.url_validator = URLValidator()

    def get_origin(self, url: str) -> str:
        target = self.url_validator.validate(url)
        return f"{target.scheme}://{target.hostname}"

    def create_scope(
        self,
        website_url: str,
        additional_origins: tuple[str, ...] = (),
    ) -> WebsiteScope:
        origins = {
            self.get_origin(website_url),
        }

        for origin in additional_origins:
            origins.add(self.get_origin(origin))

        return WebsiteScope(authorized_origins=frozenset(origins))

    def validate(
        self,
        url: str,
        scope: WebsiteScope,
    ) -> ScopeDecision:
        try:
            target = self.url_validator.validate(url)
        except URLValidationError:
            return ScopeDecision(
                allowed=False,
                code="INVALID_URL",
                reason="Target URL is invalid.",
            )

        origin = f"{target.scheme}://{target.hostname}"

        if origin not in scope.authorized_origins:
            return ScopeDecision(
                allowed=False,
                code="OUTSIDE_WEBSITE_SCOPE",
                reason="Target origin is not authorized.",
            )

        return ScopeDecision(
            allowed=True,
            code="WITHIN_WEBSITE_SCOPE",
            reason="Target origin is within authorized scope.",
            normalized_url=target.normalized_url,
        )

    def validate_redirect(
        self,
        source_url: str,
        destination_url: str,
        scope: WebsiteScope,
    ) -> ScopeDecision:
        source = self.validate(source_url, scope)

        if not source.allowed:
            return source

        destination = self.validate(
            destination_url,
            scope,
        )

        if not destination.allowed:
            return destination

        source_target = self.url_validator.validate(source_url)
        destination_target = self.url_validator.validate(destination_url)

        if source_target.scheme == "https" and destination_target.scheme == "http":
            return ScopeDecision(
                allowed=False,
                code="HTTPS_DOWNGRADE_BLOCKED",
                reason="HTTPS to HTTP redirect is not allowed.",
            )

        return destination
