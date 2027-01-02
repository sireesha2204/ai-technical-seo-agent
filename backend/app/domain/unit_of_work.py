"""Persistence-independent unit of work contracts."""

from types import TracebackType
from typing import Protocol, Self

from app.domain.exceptions import DomainError
from app.domain.repository_contracts import (
    ExecutionRepository,
    ProjectMembershipRepository,
    ProjectRepository,
    UserRepository,
    WebsiteAuthorizationRepository,
    WebsiteConfigurationRepository,
    WebsiteRepository,
)


class UnitOfWorkError(DomainError):
    """Base error for unit of work operations."""

    code = "UNIT_OF_WORK_ERROR"


class UnitOfWorkStateError(UnitOfWorkError):
    """Raised for an invalid unit of work lifecycle operation."""

    code = "INVALID_UNIT_OF_WORK_STATE"


class UnitOfWork(Protocol):
    """Coordinate repositories within one transaction boundary."""

    @property
    def users(self) -> UserRepository: ...

    @property
    def projects(self) -> ProjectRepository: ...

    @property
    def memberships(self) -> ProjectMembershipRepository: ...

    @property
    def websites(self) -> WebsiteRepository: ...

    @property
    def website_authorizations(
        self,
    ) -> WebsiteAuthorizationRepository: ...

    @property
    def website_configurations(
        self,
    ) -> WebsiteConfigurationRepository: ...

    @property
    def executions(self) -> ExecutionRepository: ...

    def __enter__(self) -> Self:
        """Open a unit of work lifecycle."""
        ...

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        """Rollback uncommitted work and release resources."""
        ...

    def commit(self) -> None:
        """Explicitly commit the current transaction."""
        ...

    def rollback(self) -> None:
        """Discard uncommitted transaction changes."""
        ...


class UnitOfWorkFactory(Protocol):
    """Create a new independent unit of work."""

    def __call__(self) -> UnitOfWork: ...
