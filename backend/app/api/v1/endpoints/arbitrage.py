"""
Arbitrage API endpoints.
Now powered by the ArbitrageScanner service.
"""
from fastapi import APIRouter, Depends, Query

from app.core.cache import cache
from app.core.security import get_current_active_user
from app.models.user import User
from app.services.arbitrage.scanner import arb_scanner


router = APIRouter()


@router.get("/opportunities")
async def get_arbitrage_opportunities(
    min_profit: float = Query(2.0, ge=0, description="Minimum profit percentage"),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_active_user),
) -> dict:
    """
    Get current arbitrage opportunities from the live scanner.
    """
    data = arb_scanner.get_active_opportunities()
    opportunities = data["opportunities"]

    # Filter by minimum profit
    filtered = [o for o in opportunities if o.get("expected_profit_pct", 0) >= min_profit]

    return {
        "opportunities": filtered[:limit],
        "scan_count": data["scan_count"],
        "last_scan": data["last_scan"],
    }


@router.get("/history")
async def get_arbitrage_history(
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_active_user),
) -> dict:
    """Get arbitrage opportunity history."""
    return {
        "history": [],
        "message": "Historical data coming soon",
    }


@router.get("/stats")
async def get_arbitrage_stats(
    current_user: User = Depends(get_current_active_user),
) -> dict:
    """Get arbitrage statistics."""
    data = arb_scanner.get_active_opportunities()
    return {
        "total_opportunities": len(data["opportunities"]),
        "scan_count": data["scan_count"],
        "last_scan": data["last_scan"],
        "avg_profit_pct": (
            sum(o.get("expected_profit_pct", 0) for o in data["opportunities"])
            / max(len(data["opportunities"]), 1)
        ),
    }


@router.post("/scan")
async def trigger_arbitrage_scan(
    current_user: User = Depends(get_current_active_user),
) -> dict:
    """Trigger a manual arbitrage scan."""
    results = await arb_scanner.scan_once()
    return {
        "status": "completed",
        "opportunities_found": len(results),
        "opportunities": results,
    }
