"""Website registration persistence model."""

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    Text,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
    synonym,
)

from app.infrastructure.database.base import Base

if TYPE_CHECKING:
    from app.models.website_origin import WebsiteOrigin


class Website(Base):
    """Website registered for technical SEO analysis."""

    __tablename__ = "websites"

    __table_args__ = (
        UniqueConstraint(
            "project_id",
            "id",
            name="uq_websites_project_id",
        ),
        UniqueConstraint(
            "project_id",
            "base_url",
            name="uq_websites_project_url",
        ),
        CheckConstraint(
            "status IN ('active', 'inactive', 'archived')",
            name="valid_status",
        ),
        CheckConstraint(
            "environment IN ('DEVELOPMENT', 'STAGING', 'PRODUCTION')",
            name="valid_environment",
        ),
        CheckConstraint(
            "verification_status IN ('pending', 'verified', 'failed', 'revoked')",
            name="valid_verification_status",
        ),
        CheckConstraint(
            "octet_length(base_url) BETWEEN 1 AND 2048",
            name="valid_base_url_size",
        ).ddl_if(dialect="postgresql"),
        CheckConstraint(
            "octet_length(normalized_origin) BETWEEN 1 AND 1024",
            name="valid_origin_size",
        ).ddl_if(dialect="postgresql"),
        Index(
            "ix_websites_project_origin",
            "project_id",
            "normalized_origin",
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

    website_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    base_url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    normalized_origin: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    cms_type: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    environment: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="inactive",
        server_default="inactive",
        nullable=False,
    )

    verification_status: Mapped[str] = mapped_column(
        String(30),
        default="pending",
        server_default="pending",
        nullable=False,
    )

    verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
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

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    name = synonym("website_name")
    primary_url = synonym("base_url")

    origins: Mapped[list["WebsiteOrigin"]] = relationship(
        back_populates="website",
        passive_deletes="all",
    )
