import pytest

from app.core.security.scope_validator import (
    ScopeValidator,
    WebsiteScope,
)


@pytest.fixture
def validator() -> ScopeValidator:
    return ScopeValidator()


@pytest.fixture
def scope(
    validator: ScopeValidator,
) -> WebsiteScope:
    return validator.create_scope("https://renewlium.com")


@pytest.mark.parametrize(
    "url",
    [
        "https://renewlium.com",
        "https://renewlium.com/about",
        "https://renewlium.com/contact",
        "https://renewlium.com/robots.txt",
        "https://renewlium.com/sitemap.xml",
        "https://renewlium.com/image.webp",
        "https://RENEWLIUM.COM/about",
    ],
)
def test_internal_urls_allowed(
    validator: ScopeValidator,
    scope: WebsiteScope,
    url: str,
) -> None:
    decision = validator.validate(url, scope)

    assert decision.allowed
    assert decision.code == "WITHIN_WEBSITE_SCOPE"


@pytest.mark.parametrize(
    "url",
    [
        "https://google.com",
        "https://facebook.com",
        "https://blog.renewlium.com",
        "https://www.renewlium.com",
        "https://renewlium.com.example.com",
        "https://fake-renewlium.com",
        "http://renewlium.com",
    ],
)
def test_external_urls_blocked(
    validator: ScopeValidator,
    scope: WebsiteScope,
    url: str,
) -> None:
    decision = validator.validate(url, scope)

    assert not decision.allowed
    assert decision.code == "OUTSIDE_WEBSITE_SCOPE"


def test_authorized_subdomain(
    validator: ScopeValidator,
) -> None:
    scope = validator.create_scope(
        "https://renewlium.com",
        additional_origins=("https://blog.renewlium.com",),
    )

    decision = validator.validate(
        "https://blog.renewlium.com/article",
        scope,
    )

    assert decision.allowed


def test_invalid_url_blocked(
    validator: ScopeValidator,
    scope: WebsiteScope,
) -> None:
    decision = validator.validate(
        "http://localhost",
        scope,
    )

    assert not decision.allowed
    assert decision.code == "INVALID_URL"


def test_internal_redirect_allowed(
    validator: ScopeValidator,
    scope: WebsiteScope,
) -> None:
    decision = validator.validate_redirect(
        "https://renewlium.com/old",
        "https://renewlium.com/new",
        scope,
    )

    assert decision.allowed


def test_external_redirect_blocked(
    validator: ScopeValidator,
    scope: WebsiteScope,
) -> None:
    decision = validator.validate_redirect(
        "https://renewlium.com/old",
        "https://example.com/new",
        scope,
    )

    assert not decision.allowed


def test_unauthorized_redirect_source(
    validator: ScopeValidator,
    scope: WebsiteScope,
) -> None:
    decision = validator.validate_redirect(
        "https://example.com",
        "https://renewlium.com",
        scope,
    )

    assert not decision.allowed


def test_https_downgrade_blocked(
    validator: ScopeValidator,
) -> None:
    scope = validator.create_scope(
        "https://renewlium.com",
        additional_origins=("http://renewlium.com",),
    )

    decision = validator.validate_redirect(
        "https://renewlium.com",
        "http://renewlium.com",
        scope,
    )

    assert not decision.allowed
    assert decision.code == "HTTPS_DOWNGRADE_BLOCKED"


def test_empty_scope_denied(
    validator: ScopeValidator,
) -> None:
    scope = WebsiteScope(authorized_origins=frozenset())

    decision = validator.validate(
        "https://renewlium.com",
        scope,
    )

    assert not decision.allowed
