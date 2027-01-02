"""Framework-independent domain exceptions."""


class DomainError(Exception):
    """Base exception for domain rule violations."""

    code = "DOMAIN_ERROR"


class InvalidIdentifierError(DomainError):
    """Raised when a domain identifier is invalid."""

    code = "INVALID_IDENTIFIER"

    def __init__(self, field: str) -> None:
        self.field = field

        super().__init__(f"{field} must be a non-zero UUID.")


class ScopeMismatchError(DomainError):
    """Raised when resource scopes do not match."""

    code = "SCOPE_MISMATCH"

    def __init__(self) -> None:
        super().__init__("The requested resource does not match the expected scope.")
