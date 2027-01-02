"""Verify unit of work failure handling and resource cleanup."""

from unittest.mock import MagicMock, call

import pytest
from sqlalchemy.orm import Session

from app.domain.unit_of_work import UnitOfWorkStateError
from app.infrastructure.database.unit_of_work import (
    SqlAlchemyUnitOfWork,
)

pytestmark = pytest.mark.unit


@pytest.fixture
def session() -> MagicMock:
    return MagicMock(spec=Session)


@pytest.fixture
def uow(session: MagicMock) -> SqlAlchemyUnitOfWork:
    return SqlAlchemyUnitOfWork(MagicMock(return_value=session))


def test_session_factory_failure() -> None:
    error = RuntimeError("Synthetic session factory failure")
    factory = MagicMock(side_effect=error)
    uow = SqlAlchemyUnitOfWork(factory)

    with pytest.raises(RuntimeError) as result, uow:
        pass

    assert result.value is error
    factory.assert_called_once_with()

    with pytest.raises(UnitOfWorkStateError), uow:
        pass

    factory.assert_called_once_with()


def test_transaction_begin_failure(
    session: MagicMock,
    uow: SqlAlchemyUnitOfWork,
) -> None:
    error = RuntimeError("Synthetic transaction begin failure")
    session.begin.side_effect = error

    with pytest.raises(RuntimeError) as result, uow:
        pass

    assert result.value is error

    assert session.method_calls == [
        call.begin(),
        call.rollback(),
        call.close(),
    ]


def test_commit_failure(
    session: MagicMock,
    uow: SqlAlchemyUnitOfWork,
) -> None:
    error = RuntimeError("Synthetic commit failure")
    session.commit.side_effect = error

    with pytest.raises(RuntimeError) as result, uow:
        uow.commit()

    assert result.value is error

    assert session.method_calls == [
        call.begin(),
        call.commit(),
        call.rollback(),
        call.close(),
    ]


def test_failed_commit_prevents_transaction_reuse(
    session: MagicMock,
    uow: SqlAlchemyUnitOfWork,
) -> None:
    session.commit.side_effect = RuntimeError("Synthetic commit failure")

    with uow:
        with pytest.raises(RuntimeError):
            uow.commit()

        with pytest.raises(UnitOfWorkStateError):
            uow.commit()

        with pytest.raises(UnitOfWorkStateError):
            uow.rollback()

    session.commit.assert_called_once()
    session.rollback.assert_called_once()
    session.close.assert_called_once()


def test_rollback_failure_still_closes_session(
    session: MagicMock,
    uow: SqlAlchemyUnitOfWork,
) -> None:
    error = RuntimeError("Synthetic rollback failure")
    session.rollback.side_effect = error

    with pytest.raises(RuntimeError) as result, uow:
        uow.rollback()

    assert result.value is error

    session.rollback.assert_called_once()
    session.close.assert_called_once()
    session.commit.assert_not_called()


def test_session_close_failure(
    session: MagicMock,
    uow: SqlAlchemyUnitOfWork,
) -> None:
    error = RuntimeError("Synthetic session close failure")
    session.close.side_effect = error

    with pytest.raises(RuntimeError) as result, uow:
        pass

    assert result.value is error

    session.rollback.assert_called_once()
    session.close.assert_called_once()


def test_rollback_and_close_failure(
    session: MagicMock,
    uow: SqlAlchemyUnitOfWork,
) -> None:
    error = RuntimeError("Synthetic rollback failure")

    session.rollback.side_effect = error
    session.close.side_effect = RuntimeError("Synthetic session close failure")

    with pytest.raises(RuntimeError) as result, uow:
        pass

    assert result.value is error
    assert "Session close also failed." in error.__notes__

    session.rollback.assert_called_once()
    session.close.assert_called_once()


@pytest.mark.parametrize(
    ("rollback_fails", "close_fails"),
    [
        (True, False),
        (False, True),
        (True, True),
    ],
)
def test_application_error_preserved_during_cleanup(
    rollback_fails: bool,
    close_fails: bool,
    session: MagicMock,
    uow: SqlAlchemyUnitOfWork,
) -> None:
    error = RuntimeError("Synthetic application failure")

    if rollback_fails:
        session.rollback.side_effect = RuntimeError("Synthetic rollback failure")

    if close_fails:
        session.close.side_effect = RuntimeError("Synthetic close failure")

    with pytest.raises(RuntimeError) as result, uow:
        raise error

    assert result.value is error

    assert "Unit of work transaction cleanup failed." in error.__notes__

    session.rollback.assert_called_once()
    session.close.assert_called_once()
    session.commit.assert_not_called()


def test_commit_error_preserved_when_cleanup_fails(
    session: MagicMock,
    uow: SqlAlchemyUnitOfWork,
) -> None:
    error = RuntimeError("Synthetic commit failure")

    session.commit.side_effect = error
    session.rollback.side_effect = RuntimeError("Synthetic rollback failure")
    session.close.side_effect = RuntimeError("Synthetic session close failure")

    with pytest.raises(RuntimeError) as result, uow:
        uow.commit()

    assert result.value is error

    assert "Unit of work transaction cleanup failed." in error.__notes__

    session.commit.assert_called_once()
    session.rollback.assert_called_once()
    session.close.assert_called_once()


def test_cleanup_failure_after_successful_commit(
    session: MagicMock,
    uow: SqlAlchemyUnitOfWork,
) -> None:
    error = RuntimeError("Synthetic session close failure")
    session.close.side_effect = error

    with pytest.raises(RuntimeError) as result, uow:
        uow.commit()

    assert result.value is error

    assert "Database commit completed before cleanup failed." in error.__notes__

    session.commit.assert_called_once()
    session.close.assert_called_once()
    session.rollback.assert_not_called()


def test_keyboard_interrupt_rolls_back(
    session: MagicMock,
    uow: SqlAlchemyUnitOfWork,
) -> None:
    with pytest.raises(KeyboardInterrupt), uow:
        raise KeyboardInterrupt

    session.rollback.assert_called_once()
    session.close.assert_called_once()
    session.commit.assert_not_called()
