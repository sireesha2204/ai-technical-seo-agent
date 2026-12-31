"""Fixtures for isolated PostgreSQL integration tests."""

import os
from collections.abc import Iterator

import pytest
from sqlalchemy import create_engine
from sqlalchemy.engine import URL, Connection, Engine
from sqlalchemy.pool import NullPool


@pytest.fixture(scope="session")
def pg_engine() -> Iterator[Engine]:
    password = os.environ.get("SEO_AGENT_TEST_DB_PASSWORD")

    if not password:
        pytest.skip("Live PostgreSQL testing is not enabled.")

    url = URL.create(
        drivername="postgresql+psycopg",
        username="seo_agent_test_app",
        password=password,
        host="127.0.0.1",
        port=5432,
        database="seo_agent_test",
    )

    engine = create_engine(
        url,
        poolclass=NullPool,
        connect_args={"connect_timeout": 5},
        hide_parameters=True,
        echo=False,
    )

    try:
        with engine.connect() as connection:
            identity = connection.exec_driver_sql(
                "SELECT current_database(), current_user, current_schema()"
            ).one()

            if tuple(identity) != (
                "seo_agent_test",
                "seo_agent_test_app",
                "public",
            ):
                pytest.fail("Unexpected database identity.")

            dev_access = connection.exec_driver_sql(
                "SELECT has_database_privilege(current_user, 'seo_agent_dev', 'CONNECT')"
            ).scalar_one()

            if dev_access:
                pytest.fail("Test role has development database access.")

            can_create = connection.exec_driver_sql(
                "SELECT has_schema_privilege(current_user, 'public', 'CREATE')"
            ).scalar_one()

            if can_create:
                pytest.fail("Test role has unauthorized schema access.")

        yield engine

    finally:
        engine.dispose()


@pytest.fixture
def db_connection(
    pg_engine: Engine,
) -> Iterator[Connection]:
    with pg_engine.connect() as connection:
        transaction = connection.begin()

        try:
            yield connection
        finally:
            if transaction.is_active:
                transaction.rollback()
