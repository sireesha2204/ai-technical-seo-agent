"""Verify explicit unit of work transaction lifecycle."""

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


def test_successful_explicit_commit(
    uow: SqlAlchemyUnitOfWork,
    session: MagicMock,
) -> None:
    with uow:
        uow.commit()

    assert session.method_calls == [
        call.begin(),
        call.commit(),
        call.close(),
    ]


def test_exit_without_commit_rolls_back(
    uow: SqlAlchemyUnitOfWork,
    session: MagicMock,
) -> None:
    with uow:
        pass

    assert session.method_calls == [
        call.begin(),
        call.rollback(),
        call.close(),
    ]


def test_explicit_rollback(
    uow: SqlAlchemyUnitOfWork,
    session: MagicMock,
) -> None:
    with uow:
        uow.rollback()

    assert session.method_calls == [
        call.begin(),
        call.rollback(),
        call.close(),
    ]


def test_application_exception_rolls_back(
    uow: SqlAlchemyUnitOfWork,
    session: MagicMock,
) -> None:
    error = RuntimeError("Synthetic application failure")

    with pytest.raises(RuntimeError) as result, uow:
        raise error

    assert result.value is error

    assert session.method_calls == [
        call.begin(),
        call.rollback(),
        call.close(),
    ]


@pytest.mark.parametrize(
    "operation",
    ["commit", "rollback"],
)
def test_operation_before_enter_rejected(
    operation: str,
    uow: SqlAlchemyUnitOfWork,
    session: MagicMock,
) -> None:
    with pytest.raises(UnitOfWorkStateError):
        getattr(uow, operation)()

    session.begin.assert_not_called()
    session.commit.assert_not_called()
    session.rollback.assert_not_called()
    session.close.assert_not_called()


@pytest.mark.parametrize(
    "finalizer",
    ["commit", "rollback"],
)
@pytest.mark.parametrize(
    "operation",
    ["commit", "rollback"],
)
def test_operation_after_finalization_rejected(
    finalizer: str,
    operation: str,
    uow: SqlAlchemyUnitOfWork,
    session: MagicMock,
) -> None:
    with uow:
        getattr(uow, finalizer)()

        existing_calls = list(session.method_calls)

        with pytest.raises(UnitOfWorkStateError):
            getattr(uow, operation)()

        assert session.method_calls == existing_calls

    session.close.assert_called_once()


def test_nested_unit_of_work_reuse_rejected(
    uow: SqlAlchemyUnitOfWork,
    session: MagicMock,
) -> None:
    with uow:
        with pytest.raises(UnitOfWorkStateError), uow:
            pass

        session.close.assert_not_called()

    session.begin.assert_called_once()
    session.rollback.assert_called_once()
    session.close.assert_called_once()


def test_completed_unit_of_work_cannot_be_reused(
    uow: SqlAlchemyUnitOfWork,
    session: MagicMock,
) -> None:
    with uow:
        uow.commit()

    with pytest.raises(UnitOfWorkStateError), uow:
        pass

    session.begin.assert_called_once()
    session.commit.assert_called_once()
    session.close.assert_called_once()
    session.rollback.assert_not_called()


def test_exception_after_commit_is_not_rolled_back(
    uow: SqlAlchemyUnitOfWork,
    session: MagicMock,
) -> None:
    error = RuntimeError("Synthetic failure after commit")

    with pytest.raises(RuntimeError) as result, uow:
        uow.commit()
        raise error

    assert result.value is error

    session.commit.assert_called_once()
    session.close.assert_called_once()
    session.rollback.assert_not_called()
