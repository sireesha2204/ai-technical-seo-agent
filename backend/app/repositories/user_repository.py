"""SQLAlchemy implementation of user identity retrieval."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.exceptions import InvalidIdentifierError
from app.domain.identity import UserIdentity
from app.domain.repository_contracts import UserRepository
from app.models.user import User


class SqlAlchemyUserRepository(UserRepository):
    """Retrieve user identity without accessing credentials."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_id(self, user_id: UUID) -> UserIdentity | None:
        if not isinstance(user_id, UUID) or user_id.int == 0:
            raise InvalidIdentifierError("user_id")

        statement = select(
            User.id,
            User.status,
        ).where(
            User.id == user_id,
        )

        with self._session.no_autoflush:
            row = self._session.execute(statement).one_or_none()

        if row is None:
            return None

        return UserIdentity(
            user_id=row.id,
            status=row.status,
        )
