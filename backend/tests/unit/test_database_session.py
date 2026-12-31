from unittest.mock import MagicMock, patch

import pytest

from app.infrastructure.database.session import (
    get_db,
    session_scope,
)


@pytest.fixture
def mock_session():
    session = MagicMock()

    with patch("app.infrastructure.database.session.get_session_factory") as factory:
        factory.return_value.return_value = session
        yield session


def test_successful_transaction(mock_session):
    with session_scope() as session:
        assert session is mock_session

    mock_session.commit.assert_called_once()
    mock_session.rollback.assert_not_called()
    mock_session.close.assert_called_once()


def test_failed_transaction(mock_session):
    with pytest.raises(RuntimeError), session_scope():
        raise RuntimeError("Simulated database failure")

    mock_session.commit.assert_not_called()
    mock_session.rollback.assert_called_once()
    mock_session.close.assert_called_once()


def test_commit_failure(mock_session):
    mock_session.commit.side_effect = RuntimeError("Simulated commit failure")

    with pytest.raises(RuntimeError), session_scope():
        pass

    mock_session.rollback.assert_called_once()
    mock_session.close.assert_called_once()


def test_database_dependency(mock_session):
    dependency = get_db()

    assert next(dependency) is mock_session

    with pytest.raises(StopIteration):
        next(dependency)

    mock_session.commit.assert_called_once()
    mock_session.close.assert_called_once()


def test_dependency_failure(mock_session):
    dependency = get_db()
    next(dependency)

    with pytest.raises(RuntimeError):
        dependency.throw(RuntimeError("Request failed"))

    mock_session.rollback.assert_called_once()
    mock_session.close.assert_called_once()
