"""
API endpoints for AlphaTerminal News Feed
"""
from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any, Optional
from loguru import logger
import redis.asyncio as redis
from datetime import datetime

router = APIRouter()

# Redis client for reading streams
redis_client = None

async def get_redis_client():
    """Get or create Redis client"""
    global redis_client
    if redis_client is None:
        redis_client = await redis.from_url("redis://localhost:6379", decode_responses=True)
    return redis_client

@router.get("/news/live")
async def get_live_news(count: int = 50) -> Dict[str, Any]:
    """
    Get the latest news from the Redis stream
    """
    try:
        client = await get_redis_client()
        
        # Read last N messages from the stream
        messages = await client.xrevrange("news:raw", count=count)
        
        news_items = []
        for msg_id, data in messages:
            news_items.append({
                "id": msg_id,
                "source": data.get("source", ""),
                "headline": data.get("headline", ""),
                "impact": data.get("impact", "Low"),
                "time": data.get("time", ""),
                "actual": data.get("actual", ""),
                "forecast": data.get("forecast", ""),
                "timestamp": data.get("timestamp", "")
            })
        
        return {
            "count": len(news_items),
            "items": news_items
        }
        
    except Exception as e:
        logger.error(f"Error fetching live news: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/news/stats")
async def get_news_stats() -> Dict[str, Any]:
    """
    Get statistics about the news stream
    """
    try:
        client = await get_redis_client()
        
        # Get stream info
        info = await client.xinfo_stream("news:raw")
        
        return {
            "total_messages": info.get("length", 0),
            "first_entry": info.get("first-entry"),
            "last_entry": info.get("last-entry"),
        }
        
    except Exception as e:
        logger.error(f"Error fetching news stats: {e}")
        return {
            "total_messages": 0,
            "error": str(e)
        }
