"""
Redis cache management for Polymarket Terminal.

Provides caching, pub/sub, and rate limiting using Redis.
"""
import json
from typing import Any, Optional

import redis.asyncio as redis
from redis.asyncio import Redis

from app.core.config import settings


class CacheManager:
    """Redis-based cache manager for the application."""

    def __init__(self):
        self._redis: Optional[Redis] = None

    async def connect(self) -> None:
        """Connect to Redis."""
        self._redis = redis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True,
        )

    async def disconnect(self) -> None:
        """Disconnect from Redis."""
        if self._redis:
            await self._redis.close()

    @property
    def redis(self) -> Redis:
        """Get Redis client."""
        if not self._redis:
            raise RuntimeError("Redis not connected. Call connect() first.")
        return self._redis

    # Cache operations
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        value = await self.redis.get(key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return None

    async def set(
        self,
        key: str,
        value: Any,
        ttl: Optional[int] = None
    ) -> bool:
        """Set value in cache with optional TTL."""
        if ttl is None:
            ttl = settings.cache_ttl_seconds

        serialized = json.dumps(value) if not isinstance(value, str) else value
        return await self.redis.set(key, serialized, ex=ttl)

    async def delete(self, key: str) -> bool:
        """Delete key from cache."""
        return await self.redis.delete(key) > 0

    async def exists(self, key: str) -> bool:
        """Check if key exists in cache."""
        return await self.redis.exists(key) > 0

    async def expire(self, key: str, ttl: int) -> bool:
        """Set expiration time for key."""
        return await self.redis.expire(key, ttl)

    async def keys(self, pattern: str) -> list[str]:
        """Get keys matching pattern."""
        return await self.redis.keys(pattern)

    # Market data caching
    async def cache_market(
        self,
        market_id: str,
        data: dict,
        ttl: Optional[int] = None
    ) -> bool:
        """Cache market data."""
        key = f"market:{market_id}"
        return await self.set(key, data, ttl or settings.market_cache_ttl_seconds)

    async def get_cached_market(self, market_id: str) -> Optional[dict]:
        """Get cached market data."""
        key = f"market:{market_id}"
        return await self.get(key)

    async def cache_markets_list(
        self,
        markets: list[dict],
        ttl: Optional[int] = None
    ) -> bool:
        """Cache markets list."""
        key = "markets:all"
        return await self.set(key, markets, ttl or settings.market_cache_ttl_seconds)

    async def get_cached_markets(self) -> Optional[list[dict]]:
        """Get cached markets list."""
        key = "markets:all"
        return await self.get(key)

    # Arbitrage caching
    async def cache_arbitrage_opportunities(
        self,
        opportunities: list[dict],
        ttl: int = 10
    ) -> bool:
        """Cache arbitrage opportunities."""
        key = "arbitrage:opportunities"
        return await self.set(key, opportunities, ttl)

    async def get_cached_arbitrage(self) -> Optional[list[dict]]:
        """Get cached arbitrage opportunities."""
        key = "arbitrage:opportunities"
        return await self.get(key)

    # Whale tracking caching
    async def cache_whale_activity(
        self,
        activity: list[dict],
        ttl: int = 60
    ) -> bool:
        """Cache whale activity."""
        key = "whales:activity"
        return await self.set(key, activity, ttl)

    async def get_cached_whale_activity(self) -> Optional[list[dict]]:
        """Get cached whale activity."""
        key = "whales:activity"
        return await self.get(key)

    # Pub/Sub operations
    async def publish(self, channel: str, message: Any) -> int:
        """Publish message to channel."""
        serialized = json.dumps(message) if not isinstance(message, str) else message
        return await self.redis.publish(channel, serialized)

    async def subscribe(self, channel: str):
        """Subscribe to channel."""
        pubsub = self.redis.pubsub()
        await pubsub.subscribe(channel)
        return pubsub

    # Rate limiting
    async def rate_limit(
        self,
        key: str,
        limit: int,
        window_seconds: int = 60
    ) -> tuple[bool, int]:
        """
        Check rate limit for key.

        Returns:
            Tuple of (is_allowed, remaining_count)
        """
        current = await self.redis.get(key)

        if current is None:
            await self.redis.setex(key, window_seconds, 1)
            return True, limit - 1

        count = int(current)
        if count >= limit:
            return False, 0

        await self.redis.incr(key)
        return True, limit - count - 1

    # Counter operations
    async def increment(self, key: str, amount: int = 1) -> int:
        """Increment counter."""
        return await self.redis.incr(key, amount)

    async def decrement(self, key: str, amount: int = 1) -> int:
        """Decrement counter."""
        return await self.redis.decr(key, amount)

    async def get_counter(self, key: str) -> int:
        """Get counter value."""
        value = await self.redis.get(key)
        return int(value) if value else 0


# Global cache instance
cache = CacheManager()


async def get_cache() -> CacheManager:
    """Get cache manager instance."""
    return cache
