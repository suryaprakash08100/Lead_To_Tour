from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    Base class for all SQLAlchemy ORM models.

    Alembic will use this metadata to
    autogenerate migrations.
    """
    pass
