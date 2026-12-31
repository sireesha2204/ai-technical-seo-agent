"""Website authorization and versioned configuration models."""

from datetime import datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    Uuid,
    func,
    true,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class WebsiteAuthorization(Base):
    """Explicit website authorization record."""

    __tablename__ = "website_authorizations"

    __table_args__ = (
        ForeignKeyConstraint(
            ["project_id", "website_id"],
            ["websites.project_id", "websites.id"],
            name="fk_website_authorizations_scope",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "expires_at IS NULL OR verified_at IS NULL OR expires_at > verified_at",
            name="valid_expiration",
        ),
        CheckConstraint(
            "revoked_at IS NULL OR revoked_at >= created_at",
            name="valid_revocation",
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

    website_id: Mapped[UUID] = mapped_column(
        Uuid,
        nullable=False,
        index=True,
    )

    authorization_method: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    authorized_scope: Mapped[dict[str, object]] = mapped_column(
        JSON().with_variant(JSONB(), "postgresql"),
        nullable=False,
    )

    allowed_operations: Mapped[list[str]] = mapped_column(
        JSON().with_variant(JSONB(), "postgresql"),
        nullable=False,
    )

    evidence_reference: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    authorization_status: Mapped[str] = mapped_column(
        String(30),
        default="pending",
        server_default="pending",
        nullable=False,
    )

    verified_by: Mapped[UUID | None] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=True,
    )

    verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


class WebsiteConfiguration(Base):
    """Versioned website automation configuration."""

    __tablename__ = "website_configurations"

    __table_args__ = (
        UniqueConstraint(
            "website_id",
            "configuration_version",
            name="uq_website_configurations_version",
        ),
        ForeignKeyConstraint(
            ["project_id", "website_id"],
            ["websites.project_id", "websites.id"],
            name="fk_website_configurations_scope",
            ondelete="RESTRICT",
        ),
        CheckConstraint(
            "configuration_version >= 1",
            name="valid_version",
        ),
        CheckConstraint(
            "crawl_max_pages >= 1",
            name="valid_max_pages",
        ),
        CheckConstraint(
            "crawl_max_depth >= 0",
            name="valid_max_depth",
        ),
        CheckConstraint(
            "request_timeout_seconds >= 1",
            name="valid_request_timeout",
        ),
        CheckConstraint(
            "requests_per_second > 0",
            name="valid_request_rate",
        ),
        CheckConstraint(
            "respect_robots_txt",
            name="robots_compliance_required",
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

    website_id: Mapped[UUID] = mapped_column(
        Uuid,
        nullable=False,
        index=True,
    )

    configuration_version: Mapped[int] = mapped_column(
        nullable=False,
    )

    crawl_max_pages: Mapped[int] = mapped_column(
        nullable=False,
    )

    crawl_max_depth: Mapped[int] = mapped_column(
        nullable=False,
    )

    request_timeout_seconds: Mapped[int] = mapped_column(
        nullable=False,
    )

    requests_per_second: Mapped[Decimal] = mapped_column(
        Numeric,
        nullable=False,
    )

    respect_robots_txt: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default=true(),
        nullable=False,
    )

    allowed_resource_origins: Mapped[list[str]] = mapped_column(
        JSON().with_variant(JSONB(), "postgresql"),
        nullable=False,
    )

    execution_mode: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    configuration_data: Mapped[dict[str, object]] = mapped_column(
        JSON().with_variant(JSONB(), "postgresql"),
        nullable=False,
    )

    created_by: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
