"""Application-level user identity eligibility service."""

from app.domain.exceptions import DomainError
from app.domain.identity import UserIdentity
from app.domain.repository_contracts import UserRepository
from app.domain.unit_of_work import UnitOfWorkFactory
from app.services.commands import (
    ActorReference,
    InvalidServiceRequestError,
)


class IdentityAccessDeniedError(DomainError):
    """Raised when an actor cannot be resolved safely."""

    code = "IDENTITY_ACCESS_DENIED"

    def __init__(self) -> None:
        super().__init__("User identity is not eligible for access.")


def require_active_identity(
    repository: UserRepository,
    actor: ActorReference,
) -> UserIdentity:
    """Resolve an eligible identity using an existing transaction."""
    if not isinstance(actor, ActorReference):
        raise InvalidServiceRequestError("Actor reference is required.")

    identity = repository.get_by_id(actor.user_id)

    if (
        not isinstance(identity, UserIdentity)
        or identity.user_id != actor.user_id
        or not identity.is_active
    ):
        raise IdentityAccessDeniedError()

    return identity


class UserIdentityService:
    """Resolve internal user identities without authenticating them."""

    def __init__(
        self,
        unit_of_work_factory: UnitOfWorkFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory

    def resolve(
        self,
        actor: ActorReference,
    ) -> UserIdentity:
        if not isinstance(actor, ActorReference):
            raise InvalidServiceRequestError("Actor reference is required.")

        with self._unit_of_work_factory() as uow:
            return require_active_identity(
                uow.users,
                actor,
            )
