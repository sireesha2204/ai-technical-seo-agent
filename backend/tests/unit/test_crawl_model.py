"""Verify crawl persistence model contracts."""

from uuid import uuid4

import pytest
from sqlalchemy import (
    CheckConstraint,
    ForeignKeyConstraint,
    UniqueConstraint,
)
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from app.models import CrawlPage, CrawlRun


@pytest.mark.unit
def test_create_crawl_run() -> None:
    run = CrawlRun(
        project_id=uuid4(),
        website_id=uuid4(),
        execution_id=uuid4(),
        crawl_status="running",
        crawl_configuration={"max_pages": 100},
        discovered_pages=50,
        processed_pages=20,
        failed_pages=2,
    )

    assert run.discovered_pages == 50
    assert run.processed_pages == 20
    assert run.failed_pages == 2


@pytest.mark.unit
def test_create_crawl_page() -> None:
    page = CrawlPage(
        project_id=uuid4(),
        crawl_run_id=uuid4(),
        requested_url="https://example.com/",
        normalized_url="https://example.com/",
        final_url="https://example.com/",
        crawl_depth=0,
        http_status=200,
        content_type="text/html",
        response_time_ms=150,
        response_size_bytes=2048,
        page_title="Example Website",
        meta_description="Example description",
        robots_directives={"index": True},
        indexability_status="eligible",
        observation_status="success",
    )

    assert page.http_status == 200
    assert page.crawl_depth == 0
    assert page.response_time_ms == 150
    assert page.indexability_status == "eligible"


@pytest.mark.unit
def test_crawl_counter_defaults() -> None:
    table = CrawlRun.__table__

    assert table.c.discovered_pages.default.arg == 0
    assert table.c.processed_pages.default.arg == 0
    assert table.c.failed_pages.default.arg == 0


@pytest.mark.unit
def test_nullable_page_observations() -> None:
    table = CrawlPage.__table__

    assert table.c.http_status.nullable
    assert table.c.final_url.nullable
    assert table.c.response_time_ms.nullable
    assert table.c.response_size_bytes.nullable
    assert table.c.page_title.nullable
    assert table.c.canonical_url.nullable

    assert not table.c.normalized_url.nullable


@pytest.mark.unit
def test_crawl_execution_scope() -> None:
    constraint = next(
        item
        for item in CrawlRun.__table__.constraints
        if isinstance(item, ForeignKeyConstraint) and item.name == "fk_crawl_runs_execution_scope"
    )

    assert constraint.column_keys == [
        "project_id",
        "website_id",
        "execution_id",
    ]

    assert [element.target_fullname for element in constraint.elements] == [
        "agent_executions.project_id",
        "agent_executions.website_id",
        "agent_executions.id",
    ]


@pytest.mark.unit
def test_crawl_page_project_scope() -> None:
    constraint = next(
        item
        for item in CrawlPage.__table__.constraints
        if isinstance(item, ForeignKeyConstraint) and item.name == "fk_crawl_pages_run_scope"
    )

    assert constraint.column_keys == [
        "project_id",
        "crawl_run_id",
    ]

    assert [element.target_fullname for element in constraint.elements] == [
        "crawl_runs.project_id",
        "crawl_runs.id",
    ]


@pytest.mark.unit
def test_normalized_url_uniqueness() -> None:
    assert any(
        isinstance(item, UniqueConstraint)
        and list(item.columns.keys()) == ["crawl_run_id", "normalized_url"]
        for item in CrawlPage.__table__.constraints
    )


@pytest.mark.unit
@pytest.mark.parametrize(
    "expression",
    [
        "discovered_pages >= 0",
        "processed_pages >= 0",
        "failed_pages >= 0",
        "completed_at >= started_at",
    ],
)
def test_crawl_run_constraints(expression: str) -> None:
    assert any(
        isinstance(item, CheckConstraint) and expression in str(item.sqltext)
        for item in CrawlRun.__table__.constraints
    )


@pytest.mark.unit
@pytest.mark.parametrize(
    "expression",
    [
        "crawl_depth >= 0",
        "http_status BETWEEN 100 AND 599",
        "response_time_ms >= 0",
        "response_size_bytes >= 0",
        "octet_length(normalized_url) BETWEEN 1 AND 2048",
    ],
)
def test_crawl_page_constraints(expression: str) -> None:
    assert any(
        isinstance(item, CheckConstraint) and expression in str(item.sqltext)
        for item in CrawlPage.__table__.constraints
    )


@pytest.mark.unit
def test_postgresql_crawl_run_schema() -> None:
    ddl = str(CreateTable(CrawlRun.__table__).compile(dialect=postgresql.dialect()))

    assert "JSONB" in ddl
    assert "FOREIGN KEY" in ddl
    assert "CHECK" in ddl


@pytest.mark.unit
def test_postgresql_crawl_page_schema() -> None:
    ddl = str(CreateTable(CrawlPage.__table__).compile(dialect=postgresql.dialect()))

    assert "JSONB" in ddl
    assert "BIGINT" in ddl
    assert "UNIQUE" in ddl
    assert "FOREIGN KEY" in ddl
    assert "octet_length(normalized_url)" in ddl
