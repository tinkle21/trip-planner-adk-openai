"""
Session service factory.
Creates the appropriate session backend based on configuration.
"""

from __future__ import annotations

from google.adk.sessions import InMemorySessionService

from src.config import get_settings
from src.core.logging import get_logger

logger = get_logger(__name__)


def create_session_service():
    """
    Factory to create session service based on config.
    
    Supports:
    - memory: InMemorySessionService (development)
    - redis: Redis-backed sessions (staging/production)
    - postgresql: PostgreSQL-backed sessions (production)
    """
    settings = get_settings()
    backend = settings.session_backend.value

    if backend == "memory":
        logger.info("session_backend", backend="memory")
        return InMemorySessionService()

    elif backend == "redis":
        # Redis session support — requires google-adk[redis]
        logger.info("session_backend", backend="redis", url=settings.redis_url)
        try:
            from google.adk.sessions import RedisSessionService
            return RedisSessionService(redis_url=settings.redis_url)
        except ImportError:
            logger.warning("redis_unavailable", fallback="memory")
            return InMemorySessionService()

    elif backend == "postgresql":
        logger.info("session_backend", backend="postgresql")
        try:
            from google.adk.sessions import DatabaseSessionService
            return DatabaseSessionService(db_url=settings.database_url)
        except ImportError:
            logger.warning("postgresql_unavailable", fallback="memory")
            return InMemorySessionService()

    else:
        logger.warning("unknown_backend", backend=backend, fallback="memory")
        return InMemorySessionService()
