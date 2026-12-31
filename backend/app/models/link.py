"""Website link observation persistence model."""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    JSON,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    String,
    Text,
    Uuid,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class LinkObservation(Base):
    """Observed link extracted from a crawled page."""

    __tablename__ = "link_observations"

    __table_args__ = (
        ForeignKeyConstraint(
            ["project_id", "source_page_id"],
            [
                "crawl_pages.project_id",
                "crawl_pages.id",
            ],
            name="fk_link_observations_page_scope",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "observed_http_status IS NULL OR observed_http_status BETWEEN 100 AND 599",
            name="valid_http_status",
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

    source_page_id: Mapped[UUID] = mapped_column(
        Uuid,
        nullable=False,
        index=True,
    )

    destination_url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    normalized_destination: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    link_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    anchor_text: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    rel_attributes: Mapped[list[str]] = mapped_column(
        JSON().with_variant(JSONB(), "postgresql"),
        nullable=False,
    )

    observed_http_status: Mapped[int | None] = mapped_column(
        nullable=True,
    )

    validation_status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    observed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
