import socket
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from ipaddress import IPv6Address, ip_address

from app.core.security.url_validator import (
    URLValidator,
    ValidatedURL,
)


class NetworkSecurityError(ValueError):
    """Raised when a network destination is not permitted."""


@dataclass(frozen=True, slots=True)
class NetworkDecision:
    target: ValidatedURL
    addresses: tuple[str, ...]


def resolve_hostname(
    hostname: str,
    port: int,
) -> tuple[str, ...]:
    try:
        records = socket.getaddrinfo(
            hostname,
            port,
            family=socket.AF_UNSPEC,
            type=socket.SOCK_STREAM,
        )
    except OSError as exc:
        raise NetworkSecurityError("DNS resolution failed.") from exc

    return tuple(sorted({str(record[4][0]) for record in records}))


class NetworkPolicy:
    """Validate resolved network destinations."""

    def __init__(
        self,
        resolver: Callable[[str, int], Sequence[str]] = resolve_hostname,
    ) -> None:
        self.resolver = resolver
        self.url_validator = URLValidator()

    def validate_ip(self, address: str) -> str:
        try:
            ip = ip_address(address)
        except ValueError as exc:
            raise NetworkSecurityError("Invalid network address.") from exc

        if isinstance(ip, IPv6Address):
            if ip.ipv4_mapped is not None:
                raise NetworkSecurityError("Mapped IPv6 addresses are not supported.")

            if ip.sixtofour is not None or ip.teredo is not None or ip.scope_id is not None:
                raise NetworkSecurityError("Special IPv6 addresses are not supported.")

        if (
            not ip.is_global
            or ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_reserved
            or ip.is_multicast
            or ip.is_unspecified
        ):
            raise NetworkSecurityError("Restricted network destination.")

        return str(ip)

    def validate_destination(
        self,
        url: str,
    ) -> NetworkDecision:
        target = self.url_validator.validate(url)

        try:
            addresses = self.resolver(
                target.hostname,
                target.port,
            )
        except OSError as exc:
            raise NetworkSecurityError("DNS resolution failed.") from exc

        if not addresses:
            raise NetworkSecurityError("No network addresses were resolved.")

        if len(addresses) > 32:
            raise NetworkSecurityError("Too many resolved network addresses.")

        validated_addresses = tuple(sorted({self.validate_ip(address) for address in addresses}))

        return NetworkDecision(
            target=target,
            addresses=validated_addresses,
        )
