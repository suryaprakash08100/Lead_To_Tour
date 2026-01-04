from typing import Generator

from fastapi import Depends
from sqlalchemy.orm import Session
import redis

from settings import get_settings
from db.session import SessionLocal


# ============================
# Settings Dependency
# ============================

def get_app_settings():
    """
    Provides application settings.
    Cached via lru_cache in settings.py
    """
    return get_settings()


# ============================
# Database Dependency
# ============================

def get_db() -> Generator[Session, None, None]:
    """
    Provides a SQLAlchemy DB session per request.

    - Open session at request start
    - Commit/rollback handled by services
    - Close session after request
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ============================
# Redis Dependency
# ============================

def get_redis_client(
    settings=Depends(get_app_settings),
):
    """
    Provides a Redis client.

    Redis is used for:
    - Deduplication
    - Idempotency keys
    - Slot locks
    """
    return redis.Redis.from_url(
        settings.redis_url,
        decode_responses=True,
    )
