import pytest

from app.core.security.url_validator import (
    URLValidationError,
    URLValidator,
)


@pytest.fixture
def validator() -> URLValidator:
    return URLValidator()


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        (
            "https://renewlium.com",
            "https://renewlium.com/",
        ),
        (
            "renewlium.com",
            "https://renewlium.com/",
        ),
        (
            "http://example.com",
            "http://example.com/",
        ),
        (
            "https://EXAMPLE.COM",
            "https://example.com/",
        ),
        (
            "https://example.com/about",
            "https://example.com/about",
        ),
        (
            "https://example.com:443",
            "https://example.com/",
        ),
        (
            "https://example.com/page#section",
            "https://example.com/page",
        ),
        (
            "https://example.com/search?q=seo",
            "https://example.com/search?q=seo",
        ),
    ],
)
def test_valid_urls(
    validator: URLValidator,
    url: str,
    expected: str,
) -> None:
    result = validator.validate(url)

    assert result.normalized_url == expected


@pytest.mark.parametrize(
    "url",
    [
        "",
        "   ",
        "ftp://example.com",
        "file:///C:/Windows",
        "javascript:alert(1)",
        "http://localhost",
        "http://127.0.0.1",
        "http://192.168.1.1",
        "http://10.0.0.1",
        "http://169.254.169.254",
        "http://[::1]",
        "http://example.local",
        "http://example.internal",
        "https://user:password@example.com",
        "https://example.com:8080",
        "https://example.com:99999",
        "https://",
        "https://exa mple.com",
        "https://example..com",
        "https://-example.com",
        "https://%65xample.com",
        "//example.com",
        "http://2130706433",
        "http://127.1",
        "https://example.com:0",
    ],
)
def test_invalid_urls(
    validator: URLValidator,
    url: str,
) -> None:
    with pytest.raises(URLValidationError):
        validator.validate(url)


def test_validated_url_metadata(
    validator: URLValidator,
) -> None:
    result = validator.validate("https://renewlium.com")

    assert result.hostname == "renewlium.com"
    assert result.scheme == "https"
    assert result.port == 443


def test_url_length_limit(
    validator: URLValidator,
) -> None:
    url = "https://example.com/" + ("a" * 2050)

    with pytest.raises(URLValidationError):
        validator.validate(url)


def test_backslash_rejected(
    validator: URLValidator,
) -> None:
    with pytest.raises(URLValidationError):
        validator.validate("https://example.com\\path")
