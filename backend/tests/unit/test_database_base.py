from sqlalchemy import MetaData

from app.infrastructure.database.base import Base


def test_base_metadata():
    assert isinstance(Base.metadata, MetaData)


def test_constraint_naming_conventions():
    conventions = Base.metadata.naming_convention

    for key in ("ix", "uq", "ck", "fk", "pk"):
        assert key in conventions
