"""Authorized website origin persistence model."""

import re
from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    Uuid,
    false,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates

from app.infrastructure.database.base import Base

if TYPE_CHECKING:
    from app.models.website import Website


class WebsiteOrigin(Base):
    """Explicitly registered website origin."""

    __tablename__ = "website_origins"

    __table_args__ = (
        Index(
            "uq_website_origins_primary",
            "website_id",
            unique=True,
            postgresql_where=text("is_primary"),
            sqlite_where=text("is_primary = 1"),
        ),
        UniqueConstraint(
            "website_id",
            "scheme",
            "hostname",
            "port",
            name="uq_website_origins_identity",
        ),
        CheckConstraint(
            "scheme IN ('http', 'https')",
            name="valid_scheme",
        ),
        CheckConstraint(
            "port BETWEEN 1 AND 65535",
            name="valid_port",
        ),
        CheckConstraint(
            "hostname = lower(hostname)",
            name="normalized_hostname",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        Uuid,
        primary_key=True,
        default=uuid4,
    )

    website_id: Mapped[UUID] = mapped_column(
        ForeignKey("websites.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    scheme: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
    )

    hostname: Mapped[str] = mapped_column(
        String(253),
        nullable=False,
    )

    port: Mapped[int] = mapped_column(
        nullable=False,
    )

    is_primary: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=false(),
        nullable=False,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        server_default=false(),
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

    website: Mapped["Website"] = relationship(
        back_populates="origins",
    )

    @validates("scheme")
    def validate_scheme(self, key: str, value: str) -> str:
        normalized = value.strip().lower()

        if normalized not in {"http", "https"}:
            raise ValueError("Unsupported origin scheme.")

        return normalized

    @validates("hostname")
    def validate_hostname(self, key: str, value: str) -> str:
        normalized = value.strip().rstrip(".").lower()

        try:
            normalized = normalized.encode("idna").decode("ascii")
        except UnicodeError as exc:
            raise ValueError("Invalid hostname.") from exc

        if not normalized or len(normalized) > 253:
            raise ValueError("Invalid hostname length.")

        labels = normalized.split(".")

        for label in labels:
            if not re.fullmatch(
                r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?",
                label,
            ):
                raise ValueError("Invalid hostname label.")

        return normalized

    @validates("port")
    def validate_port(self, key: str, value: int) -> int:
        if type(value) is not int or not 1 <= value <= 65535:
            raise ValueError("Invalid origin port.")

        return value
