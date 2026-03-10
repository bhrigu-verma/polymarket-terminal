"""
Markets API endpoints.
"""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from sqlalchemy.orm import selectinload

from app.core.db import get_db
from app.core.cache import cache
from app.models.market import Market
from app.models.user import User
from app.core.security import get_current_active_user


router = APIRouter()


@router.get("")
async def get_markets(
    platform: Optional[str] = Query(None, description="Filter by platform (polymarket, kalshi)"),
    status: Optional[str] = Query(None, description="Filter by status (active, closed, resolved)"),
    category: Optional[str] = Query(None, description="Filter by category"),
    min_volume: Optional[float] = Query(None, description="Minimum 24h volume"),
    limit: int = Query(50, ge=1, le=200, description="Number of markets to return"),
    offset: int = Query(0, ge=0, description="Offset for pagination"),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Get list of markets with optional filters.

    Returns:
        dict: Markets list with pagination info
    """
    # Try cache first
    cache_key = f"markets:{platform}:{status}:{category}:{min_volume}:{limit}:{offset}"
    cached = await cache.get(cache_key)
    if cached:
        return cached

    # Build query
    query = select(Market)

    if platform:
        query = query.where(Market.platform == platform)
    if status:
        query = query.where(Market.status == status)
    if category:
        query = query.where(Market.category == category)
    if min_volume:
        query = query.where(Market.volume_24h >= min_volume)

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # Get markets
    query = query.order_by(desc(Market.volume_24h)).offset(offset).limit(limit)
    result = await db.execute(query)
    markets = result.scalars().all()

    # Serialize
    markets_data = [
        {
            "id": m.id,
            "platform": m.platform,
            "question": m.question,
            "yes_price": m.yes_price,
            "no_price": m.no_price,
            "volume_24h": m.volume_24h,
            "volume_total": m.volume_total,
            "liquidity": m.liquidity,
            "category": m.category,
            "status": m.status,
            "end_date": m.end_date.isoformat() if m.end_date else None,
        }
        for m in markets
    ]

    response = {
        "items": markets_data,
        "total": total,
        "limit": limit,
        "offset": offset,
    }

    # Cache for 5 seconds
    await cache.set(cache_key, response, ttl=5)

    return response


@router.get("/search")
async def search_markets(
    q: str = Query(..., min_length=1, description="Search query"),
    limit: int = Query(20, ge=1, le=100, description="Number of results"),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Search markets by question text.

    Returns:
        dict: Search results
    """
    # Try cache first
    cache_key = f"search:{q}:{limit}"
    cached = await cache.get(cache_key)
    if cached:
        return cached

    query = (
        select(Market)
        .where(Market.question.ilike(f"%{q}%"))
        .order_by(desc(Market.volume_24h))
        .limit(limit)
    )

    result = await db.execute(query)
    markets = result.scalars().all()

    results = [
        {
            "id": m.id,
            "platform": m.platform,
            "question": m.question,
            "yes_price": m.yes_price,
            "no_price": m.no_price,
            "volume_24h": m.volume_24h,
        }
        for m in markets
    ]

    response = {"results": results, "count": len(results)}

    await cache.set(cache_key, response, ttl=30)

    return response


@router.get("/trending")
async def get_trending_markets(
    limit: int = Query(10, ge=1, le=50, description="Number of markets"),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Get trending markets by volume change.

    Returns:
        dict: Trending markets
    """
    # Try cache first
    cache_key = f"trending:{limit}"
    cached = await cache.get(cache_key)
    if cached:
        return cached

    query = (
        select(Market)
        .where(Market.status == "active")
        .order_by(desc(Market.volume_24h))
        .limit(limit)
    )

    result = await db.execute(query)
    markets = result.scalars().all()

    trending = [
        {
            "id": m.id,
            "platform": m.platform,
            "question": m.question,
            "yes_price": m.yes_price,
            "no_price": m.no_price,
            "volume_24h": m.volume_24h,
            "liquidity": m.liquidity,
        }
        for m in markets
    ]

    response = {"trending": trending}

    await cache.set(cache_key, response, ttl=30)

    return response


@router.get("/{market_id}")
async def get_market(
    market_id: str,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Get detailed market information.

    Args:
        market_id: Market ID

    Returns:
        dict: Market details
    """
    # Try cache first
    cached = await cache.get_cached_market(market_id)
    if cached:
        return cached

    query = select(Market).where(Market.id == market_id)
    result = await db.execute(query)
    market = result.scalar_one_or_none()

    if not market:
        raise HTTPException(status_code=404, detail="Market not found")

    response = {
        "id": market.id,
        "platform": market.platform,
        "question": market.question,
        "description": market.description,
        "yes_price": market.yes_price,
        "no_price": market.no_price,
        "volume_24h": market.volume_24h,
        "volume_total": market.volume_total,
        "liquidity": market.liquidity,
        "category": market.category,
        "tags": market.tags,
        "status": market.status,
        "resolved_outcome": market.resolved_outcome,
        "start_date": market.start_date.isoformat() if market.start_date else None,
        "end_date": market.end_date.isoformat() if market.end_date else None,
        "created_at": market.created_at.isoformat() if market.created_at else None,
        "updated_at": market.updated_at.isoformat() if market.updated_at else None,
    }

    await cache.cache_market(market_id, response)

    return response


@router.get("/{market_id}/orderbook")
async def get_market_orderbook(
    market_id: str,
) -> dict:
    """
    Get market orderbook (from exchange API).

    Args:
        market_id: Market ID

    Returns:
        dict: Orderbook data
    """
    # Try cache first
    cache_key = f"orderbook:{market_id}"
    cached = await cache.get(cache_key)
    if cached:
        return cached

    # This would fetch from the actual exchange API
    # For now, return mock data structure
    response = {
        "market_id": market_id,
        "bids": [],
        "asks": [],
        "spread": 0.0,
    }

    await cache.set(cache_key, response, ttl=2)

    return response


@router.get("/{market_id}/trades")
async def get_market_trades(
    market_id: str,
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Get recent trades for a market.

    Args:
        market_id: Market ID
        limit: Number of trades

    Returns:
        dict: Recent trades
    """
    from app.models.trade import Trade

    query = (
        select(Trade)
        .where(Trade.market_id == market_id)
        .order_by(desc(Trade.executed_at))
        .limit(limit)
    )

    result = await db.execute(query)
    trades = result.scalars().all()

    return {
        "trades": [
            {
                "id": t.id,
                "side": t.side,
                "outcome": t.outcome,
                "price": t.price,
                "shares": t.shares,
                "total_value": t.total_value,
                "executed_at": t.executed_at.isoformat(),
            }
            for t in trades
        ]
    }
