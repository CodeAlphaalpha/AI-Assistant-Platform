"""Redis caching utilities for LinguaAI."""

import json
import pickle
from typing import Any, Optional, Union
from functools import wraps
import hashlib

import redis.asyncio as aioredis
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger("cache")

# Global Redis client instance
_redis_client: Optional[aioredis.Redis] = None


async def get_redis_client() -> aioredis.Redis:
    """Get or create Redis client singleton."""
    global _redis_client
    if _redis_client is None:
        _redis_client = await aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=False,
            max_connections=50,
        )
        logger.info("Redis client initialized")
    return _redis_client


async def close_redis_client():
    """Close Redis client connection."""
    global _redis_client
    if _redis_client:
        await _redis_client.close()
        _redis_client = None
        logger.info("Redis client closed")


class Cache:
    """Redis cache manager with automatic serialization."""

    def __init__(self, prefix: str = "linguaai"):
        self.prefix = prefix

    def _make_key(self, key: str) -> str:
        """Generate prefixed cache key."""
        return f"{self.prefix}:{key}"

    async def get(self, key: str, default: Any = None) -> Any:
        """Get value from cache."""
        try:
            client = await get_redis_client()
            value = await client.get(self._make_key(key))
            if value is None:
                return default
            return pickle.loads(value)
        except Exception as e:
            logger.error(f"Cache get error for key '{key}': {e}")
            return default

    async def set(
        self,
        key: str,
        value: Any,
        expire: Optional[int] = None,
    ) -> bool:
        """
        Set value in cache.
        
        Args:
            key: Cache key
            value: Value to cache (will be pickled)
            expire: Expiration time in seconds (None = no expiration)
        """
        try:
            client = await get_redis_client()
            serialized = pickle.dumps(value)
            if expire:
                await client.setex(self._make_key(key), expire, serialized)
            else:
                await client.set(self._make_key(key), serialized)
            return True
        except Exception as e:
            logger.error(f"Cache set error for key '{key}': {e}")
            return False

    async def delete(self, key: str) -> bool:
        """Delete key from cache."""
        try:
            client = await get_redis_client()
            await client.delete(self._make_key(key))
            return True
        except Exception as e:
            logger.error(f"Cache delete error for key '{key}': {e}")
            return False

    async def exists(self, key: str) -> bool:
        """Check if key exists in cache."""
        try:
            client = await get_redis_client()
            return bool(await client.exists(self._make_key(key)))
        except Exception as e:
            logger.error(f"Cache exists error for key '{key}': {e}")
            return False

    async def clear_pattern(self, pattern: str) -> int:
        """
        Delete all keys matching pattern.
        
        Args:
            pattern: Redis pattern (e.g., "user:*")
        
        Returns:
            Number of keys deleted
        """
        try:
            client = await get_redis_client()
            full_pattern = self._make_key(pattern)
            keys = []
            async for key in client.scan_iter(match=full_pattern):
                keys.append(key)
            if keys:
                return await client.delete(*keys)
            return 0
        except Exception as e:
            logger.error(f"Cache clear_pattern error for pattern '{pattern}': {e}")
            return 0

    async def increment(self, key: str, amount: int = 1) -> int:
        """Increment integer value."""
        try:
            client = await get_redis_client()
            return await client.incrby(self._make_key(key), amount)
        except Exception as e:
            logger.error(f"Cache increment error for key '{key}': {e}")
            return 0

    async def get_ttl(self, key: str) -> int:
        """Get time-to-live for key in seconds."""
        try:
            client = await get_redis_client()
            return await client.ttl(self._make_key(key))
        except Exception as e:
            logger.error(f"Cache ttl error for key '{key}': {e}")
            return -1


# Global cache instance
cache = Cache()


def cache_key(*args, **kwargs) -> str:
    """Generate cache key from function arguments."""
    key_data = f"{args}:{sorted(kwargs.items())}"
    return hashlib.md5(key_data.encode()).hexdigest()


def cached(expire: int = 300, prefix: str = "func"):
    """
    Decorator to cache function results.
    
    Args:
        expire: Cache expiration in seconds (default: 5 minutes)
        prefix: Cache key prefix
    
    Example:
        @cached(expire=600, prefix="translation")
        async def translate_text(text: str, lang: str):
            # expensive operation
            return result
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Generate cache key
            key = f"{prefix}:{func.__name__}:{cache_key(*args, **kwargs)}"
            
            # Try to get from cache
            result = await cache.get(key)
            if result is not None:
                logger.debug(f"Cache HIT: {key}")
                return result
            
            # Cache miss - execute function
            logger.debug(f"Cache MISS: {key}")
            result = await func(*args, **kwargs)
            
            # Store in cache
            await cache.set(key, result, expire=expire)
            return result
        return wrapper
    return decorator
