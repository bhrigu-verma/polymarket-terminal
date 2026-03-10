"""
Whale tracking API endpoints.
Powered by WhaleTracker service.
"""
from fastapi import APIRouter, Depends, Query

from app.core.cache import cache
from app.core.security import get_current_active_user
from app.models.user import User
from app.services.whales.tracker import whale_tracker
from app.services.exchanges.polymarket import polymarket_client


router = APIRouter()


@router.get("/activity")
async def get_whale_activity(
    limit: int = Query(50, ge=1, le=200),
    min_value: float = Query(10000, ge=0, description="Minimum trade value"),
    current_user: User = Depends(get_current_active_user),
) -> dict:
    """Get recent whale activity."""
    activities = [
        a for a in whale_tracker.recent_activity
        if a.get("position_value", 0) >= min_value
    ]
    return {"activities": activities[:limit]}


@router.get("/top-holders")
async def get_top_whales(
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
) -> dict:
    """Get top whales by volume."""
    # Sort whale_data by total_volume
    sorted_whales = sorted(
        whale_tracker.whale_data.values(),
        key=lambda w: w.get("total_volume", 0),
        reverse=True,
    )
    return {"whales": sorted_whales[:limit]}


@router.get("/signals")
async def get_whale_signals(
    current_user: User = Depends(get_current_active_user),
) -> dict:
    """Get whale trading signals (for copy trading)."""
    signals = whale_tracker.generate_signals()
    return {"signals": signals}


@router.get("/stats")
async def get_whale_stats(
    current_user: User = Depends(get_current_active_user),
) -> dict:
    """Get whale tracking statistics."""
    return whale_tracker.get_stats()


@router.post("/scan")
async def trigger_whale_scan(
    top_n: int = Query(10, ge=1, le=50, description="Number of top markets to scan"),
    current_user: User = Depends(get_current_active_user),
) -> dict:
    """Trigger a manual whale scan."""
    markets = await polymarket_client.get_markets(limit=100)
    result = await whale_tracker.scan_all_markets(markets, top_n=top_n)
    return {
        "status": "completed",
        **result,
    }
