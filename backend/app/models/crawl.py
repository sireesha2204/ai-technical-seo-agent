"""Website crawl run and page observation models."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    JSON,
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    String,
    Text,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class CrawlRun(Base):
    """Authorized website crawling session."""

    __tablename__ = "crawl_runs"

    __table_args__ = (
        UniqueConstraint(
            "project_id",
            "id",
            name="uq_crawl_runs_project_id",
        ),
        ForeignKeyConstraint(
            ["project_id", "website_id", "execution_id"],
            [
                "agent_executions.project_id",
                "agent_executions.website_id",
                "agent_executions.id",
            ],
            name="fk_crawl_runs_execution_scope",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "discovered_pages >= 0",
            name="valid_discovered_pages",
        ),
        CheckConstraint(
            "processed_pages >= 0",
            name="valid_processed_pages",
        ),
        CheckConstraint(
            "failed_pages >= 0",
            name="valid_failed_pages",
        ),
        CheckConstraint(
            "completed_at IS NULL OR completed_at >= started_at",
            name="valid_completion_time",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid4,
    )

    project_id: Mapped[UUID] = mapped_column(
        ForeignKey("projects.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    execution_id: Mapped[UUID] = mapped_column(
        Uuid,
        nullable=False,
        index=True,
    )

    website_id: Mapped[UUID] = mapped_column(
        Uuid,
        nullable=False,
        index=True,
    )

    crawl_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    crawl_configuration: Mapped[dict[str, object]] = mapped_column(
        JSON().with_variant(JSONB(), "postgresql"),
        nullable=False,
    )

    discovered_pages: Mapped[int] = mapped_column(
        default=0,
        server_default="0",
        nullable=False,
    )

    processed_pages: Mapped[int] = mapped_column(
        default=0,
        server_default="0",
        nullable=False,
    )

    failed_pages: Mapped[int] = mapped_column(
        default=0,
        server_default="0",
        nullable=False,
    )

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )


class CrawlPage(Base):
    """Observed page within a website crawl."""

    __tablename__ = "crawl_pages"

    __table_args__ = (
        UniqueConstraint(
            "project_id",
            "id",
            name="uq_crawl_pages_project_id",
        ),
        UniqueConstraint(
            "crawl_run_id",
            "normalized_url",
            name="uq_crawl_pages_normalized_url",
        ),
        ForeignKeyConstraint(
            ["project_id", "crawl_run_id"],
            [
                "crawl_runs.project_id",
                "crawl_runs.id",
            ],
            name="fk_crawl_pages_run_scope",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "crawl_depth >= 0",
            name="valid_crawl_depth",
        ),
        CheckConstraint(
            "http_status IS NULL OR http_status BETWEEN 100 AND 599",
            name="valid_http_status",
        ),
        CheckConstraint(
            "response_time_ms IS NULL OR response_time_ms >= 0",
            name="valid_response_time",
        ),
        CheckConstraint(
            "response_size_bytes IS NULL OR response_size_bytes >= 0",
            name="valid_response_size",
        ),
        CheckConstraint(
            "octet_length(normalized_url) BETWEEN 1 AND 2048",
            name="valid_normalized_url_size",
        ).ddl_if(dialect="postgresql"),
    )

    id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid4,
    )

    project_id: Mapped[UUID] = mapped_column(
        ForeignKey("projects.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    crawl_run_id: Mapped[UUID] = mapped_column(
        Uuid,
        nullable=False,
        index=True,
    )

    requested_url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    normalized_url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    final_url: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    crawl_depth: Mapped[int] = mapped_column(
        nullable=False,
        default=0,
        server_default="0",
    )

    http_status: Mapped[int | None] = mapped_column(
        nullable=True,
    )

    content_type: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    response_time_ms: Mapped[int | None] = mapped_column(
        nullable=True,
    )

    response_size_bytes: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True,
    )

    page_title: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    meta_description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    canonical_url: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    robots_directives: Mapped[dict[str, object]] = mapped_column(
        JSON().with_variant(JSONB(), "postgresql"),
        nullable=False,
    )

    indexability_status: Mapped[str] = mapped_column(
        String(40),
        nullable=False,
    )

    observation_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    observed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
