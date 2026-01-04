from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from settings import get_settings

settings = get_settings()

# ============================
# SQLAlchemy Engine
# ============================

engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,      # Detect stale connections
    pool_size=10,            # Base pool size
    max_overflow=20,         # Burst connections
    pool_recycle=1800,       # Recycle connections every 30 min
    echo=False,              # NEVER enable in production
    future=True,             # SQLAlchemy 2.x behavior
)


# ============================
# Session Factory
# ============================

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)
