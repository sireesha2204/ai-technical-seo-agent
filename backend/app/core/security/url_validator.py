import re
from dataclasses import dataclass
from ipaddress import ip_address
from urllib.parse import urlsplit, urlunsplit


class URLValidationError(ValueError):
    """Raised when a website URL violates validation rules."""


@dataclass(frozen=True, slots=True)
class ValidatedURL:
    original_url: str
    normalized_url: str
    scheme: str
    hostname: str
    port: int


class URLValidator:
    """Validate and normalize public website URLs."""

    ALLOWED_SCHEMES = frozenset({"http", "https"})

    BLOCKED_SUFFIXES = (
        ".localhost",
        ".local",
        ".internal",
        ".lan",
        ".home",
        ".test",
        ".invalid",
        ".onion",
    )

    HOST_LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")

    def validate(self, url: str) -> ValidatedURL:
        original_url = url
        url = url.strip()

        if not url:
            raise URLValidationError("Website URL is required.")

        if len(url) > 2048:
            raise URLValidationError("Website URL is too long.")

        if any(char.isspace() or ord(char) < 32 or ord(char) == 127 for char in url):
            raise URLValidationError("URL contains unsupported characters.")

        if "\\" in url:
            raise URLValidationError("Backslashes are not allowed in URLs.")

        if url.startswith("//"):
            raise URLValidationError("Protocol-relative URLs are not supported.")

        if "://" not in url:
            url = f"https://{url}"

        try:
            parsed = urlsplit(url)
            hostname = parsed.hostname
            explicit_port = parsed.port
        except ValueError as exc:
            raise URLValidationError("Invalid URL structure.") from exc

        scheme = parsed.scheme.lower()

        if scheme not in self.ALLOWED_SCHEMES:
            raise URLValidationError("Only HTTP and HTTPS are supported.")

        if not hostname:
            raise URLValidationError("Hostname is required.")

        if parsed.username is not None or parsed.password is not None:
            raise URLValidationError("Credentials are not allowed in website URLs.")

        hostname = hostname.lower().removesuffix(".")

        if "%" in hostname:
            raise URLValidationError("Encoded hostnames are not supported.")

        hostname = self.validate_hostname(hostname)

        default_port = 443 if scheme == "https" else 80
        port = explicit_port if explicit_port is not None else default_port

        if port != default_port:
            raise URLValidationError("Unsupported website port.")

        normalized_url = urlunsplit(
            (
                scheme,
                hostname,
                parsed.path or "/",
                parsed.query,
                "",
            )
        )

        return ValidatedURL(
            original_url=original_url,
            normalized_url=normalized_url,
            scheme=scheme,
            hostname=hostname,
            port=port,
        )

    def validate_hostname(self, hostname: str) -> str:
        try:
            ip_address(hostname)
        except ValueError:
            pass
        else:
            raise URLValidationError("Direct IP addresses are not supported.")

        try:
            hostname = hostname.encode("idna").decode("ascii")
        except UnicodeError as exc:
            raise URLValidationError("Invalid international hostname.") from exc

        if hostname == "localhost" or hostname.endswith(self.BLOCKED_SUFFIXES):
            raise URLValidationError("Local or restricted hostnames are not allowed.")

        if len(hostname) > 253 or "." not in hostname:
            raise URLValidationError("A valid public domain name is required.")

        labels = hostname.split(".")

        if not all(self.HOST_LABEL.fullmatch(label) for label in labels):
            raise URLValidationError("Invalid hostname format.")

        if not labels[-1][0].isalpha():
            raise URLValidationError("Invalid domain suffix.")

        return hostname
