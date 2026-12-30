import pytest

from app.core.security.network_policy import (
    NetworkPolicy,
    NetworkSecurityError,
)
from app.core.security.url_validator import (
    URLValidationError,
)


@pytest.fixture
def policy() -> NetworkPolicy:
    return NetworkPolicy()


@pytest.mark.parametrize(
    "address",
    [
        "8.8.8.8",
        "1.1.1.1",
        "2606:4700:4700::1111",
    ],
)
def test_public_addresses(
    policy: NetworkPolicy,
    address: str,
) -> None:
    assert policy.validate_ip(address) == address


@pytest.mark.parametrize(
    "address",
    [
        "127.0.0.1",
        "10.0.0.1",
        "172.16.0.1",
        "192.168.1.1",
        "169.254.169.254",
        "0.0.0.0",  # noqa: S104 - blocked address test fixture
        "224.0.0.1",
        "240.0.0.1",
        "100.64.0.1",
        "192.0.2.1",
        "255.255.255.255",
        "::1",
        "::",
        "fe80::1",
        "fc00::1",
        "ff02::1",
        "::ffff:127.0.0.1",
        "2002:7f00:1::",
        "not-an-ip",
    ],
)
def test_restricted_addresses(
    policy: NetworkPolicy,
    address: str,
) -> None:
    with pytest.raises(NetworkSecurityError):
        policy.validate_ip(address)


def test_public_destination_allowed() -> None:
    policy = NetworkPolicy(resolver=lambda host, port: ("8.8.8.8",))

    result = policy.validate_destination("https://example.com")

    assert result.target.hostname == "example.com"
    assert result.addresses == ("8.8.8.8",)


def test_private_dns_result_blocked() -> None:
    policy = NetworkPolicy(resolver=lambda host, port: ("127.0.0.1",))

    with pytest.raises(NetworkSecurityError):
        policy.validate_destination("https://example.com")


def test_mixed_dns_results_blocked() -> None:
    policy = NetworkPolicy(
        resolver=lambda host, port: (
            "8.8.8.8",
            "192.168.1.1",
        )
    )

    with pytest.raises(NetworkSecurityError):
        policy.validate_destination("https://example.com")


def test_empty_dns_result_blocked() -> None:
    policy = NetworkPolicy(resolver=lambda host, port: ())

    with pytest.raises(NetworkSecurityError):
        policy.validate_destination("https://example.com")


def test_dns_failure_blocked() -> None:
    def failed_resolver(
        host: str,
        port: int,
    ) -> tuple[str, ...]:
        raise OSError("DNS unavailable")

    policy = NetworkPolicy(resolver=failed_resolver)

    with pytest.raises(NetworkSecurityError):
        policy.validate_destination("https://example.com")


def test_invalid_url_blocked() -> None:
    policy = NetworkPolicy(resolver=lambda host, port: ("8.8.8.8",))

    with pytest.raises(URLValidationError):
        policy.validate_destination("http://localhost")


def test_excessive_dns_results_blocked() -> None:
    policy = NetworkPolicy(resolver=lambda host, port: ("8.8.8.8",) * 33)

    with pytest.raises(NetworkSecurityError):
        policy.validate_destination("https://example.com")


def test_duplicate_addresses_removed() -> None:
    policy = NetworkPolicy(
        resolver=lambda host, port: (
            "8.8.8.8",
            "8.8.8.8",
        )
    )

    result = policy.validate_destination("https://example.com")

    assert result.addresses == ("8.8.8.8",)
