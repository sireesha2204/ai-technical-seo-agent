"""User identity application service tests."""

from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from app.domain.identity import UserIdentity
from app.services.commands import (
    ActorReference,
    InvalidServiceRequestError,
)
from app.services.identity_service import (
    IdentityAccessDeniedError,
    UserIdentityService,
    require_active_identity,
)

pytestmark = pytest.mark.unit


@pytest.fixture
def actor() -> ActorReference:
    return ActorReference(uuid4())


@pytest.fixture
def uow() -> MagicMock:
    mock = MagicMock()
    mock.__enter__.return_value = mock
    mock.__exit__.return_value = False

    return mock


@pytest.fixture
def factory(uow: MagicMock) -> MagicMock:
    return MagicMock(return_value=uow)


def test_active_identity_resolved(
    actor: ActorReference,
    uow: MagicMock,
    factory: MagicMock,
) -> None:
    identity = UserIdentity(
        actor.user_id,
        "active",
    )

    uow.users.get_by_id.return_value = identity

    service = UserIdentityService(factory)

    result = service.resolve(actor)

    assert result == identity

    factory.assert_called_once_with()
    uow.__enter__.assert_called_once()

    uow.users.get_by_id.assert_called_once_with(actor.user_id)

    uow.__exit__.assert_called_once()
    uow.commit.assert_not_called()


def test_missing_identity_denied(
    actor: ActorReference,
    uow: MagicMock,
    factory: MagicMock,
) -> None:
    uow.users.get_by_id.return_value = None

    service = UserIdentityService(factory)

    with pytest.raises(IdentityAccessDeniedError):
        service.resolve(actor)

    uow.__exit__.assert_called_once()
    uow.commit.assert_not_called()


@pytest.mark.parametrize(
    "status",
    ["inactive", "suspended", "unknown"],
)
def test_ineligible_identity_denied(
    status: str,
    actor: ActorReference,
    uow: MagicMock,
    factory: MagicMock,
) -> None:
    uow.users.get_by_id.return_value = UserIdentity(
        actor.user_id,
        status,
    )

    service = UserIdentityService(factory)

    with pytest.raises(IdentityAccessDeniedError):
        service.resolve(actor)

    uow.commit.assert_not_called()


def test_mismatched_identity_denied(
    actor: ActorReference,
    uow: MagicMock,
    factory: MagicMock,
) -> None:
    uow.users.get_by_id.return_value = UserIdentity(
        uuid4(),
        "active",
    )

    service = UserIdentityService(factory)

    with pytest.raises(IdentityAccessDeniedError):
        service.resolve(actor)


def test_invalid_actor_rejected_before_transaction(
    factory: MagicMock,
) -> None:
    service = UserIdentityService(factory)

    with pytest.raises(InvalidServiceRequestError):
        service.resolve(None)

    factory.assert_not_called()


def test_repository_failure_propagates(
    actor: ActorReference,
    uow: MagicMock,
    factory: MagicMock,
) -> None:
    error = RuntimeError("Synthetic repository failure")

    uow.users.get_by_id.side_effect = error

    service = UserIdentityService(factory)

    with pytest.raises(RuntimeError) as result:
        service.resolve(actor)

    assert result.value is error

    uow.__exit__.assert_called_once()
    uow.commit.assert_not_called()


def test_existing_transaction_identity_resolution(
    actor: ActorReference,
) -> None:
    repository = MagicMock()

    repository.get_by_id.return_value = UserIdentity(
        actor.user_id,
        "active",
    )

    result = require_active_identity(
        repository,
        actor,
    )

    assert result.user_id == actor.user_id
    assert result.is_active

    repository.get_by_id.assert_called_once_with(actor.user_id)
