"""SQLAlchemy implementation of application transaction boundaries."""

from collections.abc import Callable
from types import TracebackType
from typing import Self

from sqlalchemy.orm import Session

from app.domain.repository_contracts import (
    ExecutionRepository,
    ProjectMembershipRepository,
    ProjectRepository,
    UserRepository,
    WebsiteAuthorizationRepository,
    WebsiteConfigurationRepository,
    WebsiteRepository,
)
from app.domain.unit_of_work import (
    UnitOfWork,
    UnitOfWorkStateError,
)
from app.infrastructure.database.session import get_session_factory
from app.repositories.execution_repository import (
    SqlAlchemyExecutionRepository,
)
from app.repositories.membership_repository import (
    SqlAlchemyProjectMembershipRepository,
)
from app.repositories.project_repository import (
    SqlAlchemyProjectRepository,
)
from app.repositories.user_repository import (
    SqlAlchemyUserRepository,
)
from app.repositories.website_authorization_repository import (
    SqlAlchemyWebsiteAuthorizationRepository,
)
from app.repositories.website_configuration_repository import (
    SqlAlchemyWebsiteConfigurationRepository,
)
from app.repositories.website_repository import (
    SqlAlchemyWebsiteRepository,
)


def create_transaction_session() -> Session:
    """Create a session that cannot be reopened after closing."""
    return get_session_factory()(close_resets_only=False)


class SqlAlchemyUnitOfWork(UnitOfWork):
    """Single-use transaction coordinating scoped repositories."""

    def __init__(
        self,
        session_factory: Callable[[], Session] | None = None,
    ) -> None:
        self._session_factory = (
            session_factory if session_factory is not None else create_transaction_session
        )
        self._session: Session | None = None
        self._entered = False

    def _require_active(self) -> Session:
        """Reject operations outside an active transaction."""
        if self._session is None:
            raise UnitOfWorkStateError("No active unit of work transaction.")

        return self._session

    def __enter__(self) -> Self:
        if self._entered:
            raise UnitOfWorkStateError("Unit of work instances cannot be reused.")

        self._entered = True
        self._session = self._session_factory()

        try:
            self._session.begin()
        except BaseException as error:
            self._finish(
                rollback=True,
                primary_error=error,
            )
            raise

        return self

    def _finish(
        self,
        *,
        rollback: bool,
        primary_error: BaseException | None = None,
    ) -> None:
        """Release the session without hiding a primary failure."""
        session = self._session

        if session is None:
            return

        self._session = None
        cleanup_error: BaseException | None = None

        if rollback:
            try:
                session.rollback()
            except BaseException as error:
                cleanup_error = error

        try:
            session.close()
        except BaseException as error:
            if cleanup_error is None:
                cleanup_error = error
            else:
                cleanup_error.add_note("Session close also failed.")

        if cleanup_error is not None:
            if primary_error is not None:
                primary_error.add_note("Unit of work transaction cleanup failed.")
            else:
                raise cleanup_error

    def commit(self) -> None:
        session = self._require_active()

        try:
            session.commit()
        except BaseException as error:
            self._finish(
                rollback=True,
                primary_error=error,
            )
            raise

        try:
            self._finish(rollback=False)
        except BaseException as error:
            error.add_note("Database commit completed before cleanup failed.")
            raise

    def rollback(self) -> None:
        self._require_active()
        self._finish(rollback=True)

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self._finish(
            rollback=True,
            primary_error=exc_value,
        )

    @property
    def users(self) -> UserRepository:
        return SqlAlchemyUserRepository(self._require_active())

    @property
    def projects(self) -> ProjectRepository:
        return SqlAlchemyProjectRepository(self._require_active())

    @property
    def memberships(self) -> ProjectMembershipRepository:
        return SqlAlchemyProjectMembershipRepository(self._require_active())

    @property
    def websites(self) -> WebsiteRepository:
        return SqlAlchemyWebsiteRepository(self._require_active())

    @property
    def website_authorizations(
        self,
    ) -> WebsiteAuthorizationRepository:
        return SqlAlchemyWebsiteAuthorizationRepository(self._require_active())

    @property
    def website_configurations(
        self,
    ) -> WebsiteConfigurationRepository:
        return SqlAlchemyWebsiteConfigurationRepository(self._require_active())

    @property
    def executions(self) -> ExecutionRepository:
        return SqlAlchemyExecutionRepository(self._require_active())


def create_unit_of_work() -> UnitOfWork:
    """Create an independent application unit of work."""
    return SqlAlchemyUnitOfWork()
