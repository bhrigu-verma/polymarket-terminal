"""
Redis Stream Publisher for News Items
"""
import json
from typing import Dict, Any, List
from loguru import logger
import redis.asyncio as redis

class RedisNewsPublisher:
    """
    Publishes scraped news items to Redis Streams
    """
    
    def __init__(self, redis_url: str = "redis://localhost:6379"):
        self.redis_url = redis_url
        self.redis_client = None
        
    async def connect(self):
        """Connect to Redis"""
        try:
            self.redis_client = await redis.from_url(self.redis_url, decode_responses=True)
            await self.redis_client.ping()
            logger.success("Connected to Redis")
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            self.redis_client = None
            
    async def disconnect(self):
        """Disconnect from Redis"""
        if self.redis_client:
            await self.redis_client.close()
            
    async def publish_news(self, news_item: Dict[str, Any]) -> bool:
        """
        Publish a news item to the raw news stream
        """
        if not self.redis_client:
            logger.warning("Redis not connected, skipping publish")
            return False
            
        try:
            # Convert to string format for Redis
            data = {
                "source": news_item.get("source", ""),
                "headline": news_item.get("headline", ""),
                "impact": news_item.get("impact", "Low"),
                "time": news_item.get("time", ""),
                "actual": news_item.get("actual", ""),
                "forecast": news_item.get("forecast", ""),
                "timestamp": news_item.get("timestamp", ""),
                "raw_data": json.dumps(news_item)
            }
            
            # Add to stream with auto-generated ID
            message_id = await self.redis_client.xadd("news:raw", data)
            logger.debug(f"Published news to stream: {message_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error publishing to Redis: {e}")
            return False
            
    async def publish_batch(self, news_items: List[Dict[str, Any]]) -> int:
        """
        Publish multiple news items
        Returns: number of successfully published items
        """
        count = 0
        for item in news_items:
            if await self.publish_news(item):
                count += 1
        return count

# Singleton instance
news_publisher = RedisNewsPublisher()
