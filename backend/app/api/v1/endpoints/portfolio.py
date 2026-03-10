"""
Portfolio API endpoints.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from sqlalchemy.orm import selectinload

from app.core.db import get_db
from app.models.position import Position
from app.models.trade import Trade
from app.models.market import Market
from app.models.user import User
from app.core.security import get_current_active_user


router = APIRouter()


@router.get("/positions")
async def get_positions(
    active_only: bool = Query(True, description="Show only open positions"),
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Get user's positions.

    Returns:
        dict: User's positions with PnL
    """
    query = (
        select(Position, Market)
        .join(Market, Position.market_id == Market.id)
        .where(Position.user_id == current_user.id)
    )

    if active_only:
        query = query.where(Position.is_closed == False)

    query = query.order_by(desc(Position.opened_at)).limit(limit)

    result = await db.execute(query)
    rows = result.all()

    positions = []
    total_value = 0
    total_pnl = 0

    for position, market in rows:
        current_value = position.shares * (market.yes_price if position.outcome == "yes" else market.no_price)
        unrealized = current_value - position.total_cost

        positions.append({
            "id": position.id,
            "market_id": position.market_id,
            "market_question": market.question,
            "platform": market.platform,
            "outcome": position.outcome,
            "shares": position.shares,
            "avg_price": position.avg_price,
            "total_cost": position.total_cost,
            "current_price": market.yes_price if position.outcome == "yes" else market.no_price,
            "current_value": current_value,
            "unrealized_pnl": unrealized,
            "realized_pnl": position.realized_pnl,
            "is_closed": position.is_closed,
            "opened_at": position.opened_at.isoformat(),
        })

        total_value += current_value
        total_pnl += unrealized

    return {
        "positions": positions,
        "summary": {
            "total_value": total_value,
            "total_unrealized_pnl": total_pnl,
            "position_count": len(positions),
        }
    }


@router.get("/pnl")
async def get_pnl_summary(
    period: str = Query("all", description="Period: 24h, 7d, 30d, all"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Get P&L summary for user.

    Returns:
        dict: P&L summary
    """
    # This is a simplified version - in production would calculate from trades
    query = select(
        func.sum(Position.realized_pnl).label("realized"),
        func.sum(Position.unrealized_pnl).label("unrealized"),
    ).where(
        Position.user_id == current_user.id
    )

    result = await db.execute(query)
    row = result.one()

    realized = row.realized or 0
    unrealized = row.unrealized or 0

    return {
        "realized_pnl": realized,
        "unrealized_pnl": unrealized,
        "total_pnl": realized + unrealized,
        "period": period,
    }


@router.get("/trades")
async def get_trades(
    market_id: str = Query(None, description="Filter by market"),
    side: str = Query(None, description="Filter by side: buy, sell"),
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Get user's trade history.

    Returns:
        dict: Trade history
    """
    query = (
        select(Trade, Market)
        .join(Market, Trade.market_id == Market.id)
        .where(Trade.user_id == current_user.id)
    )

    if market_id:
        query = query.where(Trade.market_id == market_id)
    if side:
        query = query.where(Trade.side == side)

    query = query.order_by(desc(Trade.executed_at)).limit(limit)

    result = await db.execute(query)
    rows = result.all()

    trades = []
    total_volume = 0

    for trade, market in rows:
        trades.append({
            "id": trade.id,
            "market_id": trade.market_id,
            "market_question": market.question,
            "side": trade.side,
            "outcome": trade.outcome,
            "price": trade.price,
            "shares": trade.shares,
            "total_value": trade.total_value,
            "fees": trade.fees,
            "status": trade.status,
            "executed_at": trade.executed_at.isoformat(),
        })
        total_volume += trade.total_value

    return {
        "trades": trades,
        "summary": {
            "total_trades": len(trades),
            "total_volume": total_volume,
        }
    }


@router.get("/summary")
async def get_portfolio_summary(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Get comprehensive portfolio summary.

    Returns:
        dict: Portfolio summary
    """
    # Get positions
    pos_query = select(Position).where(
        Position.user_id == current_user.id,
        Position.is_closed == False
    )
    pos_result = await db.execute(pos_query)
    positions = pos_result.scalars().all()

    # Get markets for position calculations
    total_value = 0
    total_cost = 0

    for pos in positions:
        total_cost += pos.total_cost

    # Get trades count
    trade_query = select(func.count(Trade.id)).where(Trade.user_id == current_user.id)
    trade_result = await db.execute(trade_query)
    trade_count = trade_result.scalar()

    return {
        "user": {
            "id": current_user.id,
            "username": current_user.username,
            "tier": current_user.tier,
        },
        "positions": {
            "count": len(positions),
            "total_cost": total_cost,
            "current_value": total_value,
        },
        "trades": {
            "total": trade_count,
        },
        "account_value": total_value,
    }
