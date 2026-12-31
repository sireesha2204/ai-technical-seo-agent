from collections.abc import Iterator
from contextlib import contextmanager
from functools import lru_cache

from sqlalchemy.orm import Session, sessionmaker

from app.infrastructure.database.engine import get_engine


@lru_cache(maxsize=1)
def get_session_factory() -> sessionmaker[Session]:
    return sessionmaker(
        bind=get_engine(),
        autoflush=False,
        expire_on_commit=False,
    )


@contextmanager
def session_scope() -> Iterator[Session]:
    session = get_session_factory()()

    try:
        yield session
        session.commit()

    except BaseException:
        session.rollback()
        raise

    finally:
        session.close()


def get_db() -> Iterator[Session]:
    with session_scope() as session:
        yield session
