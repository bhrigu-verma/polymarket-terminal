"""
Whale tracking service for detecting large traders and generating copy trading signals.

This service monitors blockchain transactions and exchange APIs for large trades,
tracks whale activity history, calculates win rates, and generates trading signals.
"""
import asyncio
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional

from loguru import logger

from app.core.config import settings
from app.core.cache import cache


@dataclass
class WhaleActivity:
    """Represents a whale's trading activity."""
    id: str
    wallet_address: str
    whale_alias: Optional[str]
    market_id: str
    market_name: str
    action: str  # buy_yes, sell_yes, buy_no, sell_no
    shares: float
    price: float
    total_value: float
    estimated_win_rate: float
    sentiment_score: float
    is_known_whale: bool
    timestamp: datetime


@dataclass
class WhaleSignal:
    """Represents a trading signal generated from whale activity."""
    id: str
    whale_address: str
    whale_alias: Optional[str]
    market_id: str
    market_name: str
    action: str
    confidence: float
    reason: str
    estimated_win_rate: float
    timestamp: datetime


class WhaleTracker:
    """
    Tracks whale activity and generates trading signals.

    A "whale" is defined as a trader with:
    - Total volume > $50,000 OR
    - Single trade > $10,000
    """

    # Known whale addresses (can be loaded from database)
    KNOWN_WHALES = {
        "0x1234...abcd": {"alias": "BigPlayer", "win_rate": 0.94},
        "0xabcd...1234": {"alias": "WhaleKing", "win_rate": 0.92},
    }

    def __init__(
        self,
        whale_threshold_usd: float = None,
        large_order_threshold_usd: float = None,
    ):
        self.whale_threshold = whale_threshold_usd or settings.whale_threshold_usd
        self.large_order_threshold = large_order_threshold_usd or settings.large_order_threshold_usd
        self._activity_history: dict[str, list[WhaleActivity]] = {}

    async def scan_markets(
        self,
        markets: list[dict],
        recent_trades: dict[str, list[dict]],
    ) -> list[WhaleSignal]:
        """
        Scan markets for whale activity and generate signals.

        Args:
            markets: List of market data
            recent_trades: Dict mapping market_id to list of recent trades

        Returns:
            List of trading signals
        """
        signals = []

        for market in markets:
            market_id = market.get("id")
            if not market_id:
                continue

            trades = recent_trades.get(market_id, [])

            # Analyze trades for whale activity
            whale_activities = self._detect_whale_trades(market, trades)

            # Generate signals from whale activity
            market_signals = self._generate_signals(market, whale_activities)
            signals.extend(market_signals)

        # Cache whale activity
        if signals:
            await self._cache_whale_activity(signals)

        return signals

    def _detect_whale_trades(
        self,
        market: dict,
        trades: list[dict],
    ) -> list[WhaleActivity]:
        """Detect whale trades from recent trade data."""
        activities = []

        for trade in trades:
            total_value = trade.get("size", 0) * trade.get("price", 0)

            # Check if this is a whale trade
            if total_value < self.large_order_threshold:
                continue

            wallet = trade.get("trader") or trade.get("wallet_address", "unknown")
            is_known = wallet in self.KNOWN_WHALES

            # Determine whale alias and historical win rate
            alias = None
            historical_win_rate = 0.5  # Default
            if is_known:
                whale_info = self.KNOWN_WHALES.get(wallet, {})
                alias = whale_info.get("alias")
                historical_win_rate = whale_info.get("win_rate", 0.5)

            # Determine action
            side = trade.get("side", "buy")
            outcome = trade.get("outcome", "yes")
            action = f"{side}_{outcome}"

            # Calculate sentiment score based on price impact
            sentiment = self._calculate_sentiment(
                trade.get("price_impact", 0),
                side
            )

            activity = WhaleActivity(
                id=f"whale_{market.get('id')}_{wallet}_{trade.get('timestamp', 0)}",
                wallet_address=wallet,
                whale_alias=alias,
                market_id=market.get("id"),
                market_name=market.get("question", "Unknown"),
                action=action,
                shares=trade.get("size", 0),
                price=trade.get("price", 0),
                total_value=total_value,
                estimated_win_rate=historical_win_rate,
                sentiment_score=sentiment,
                is_known_whale=is_known,
                timestamp=datetime.utcnow(),
            )

            activities.append(activity)

            # Track in history
            if wallet not in self._activity_history:
                self._activity_history[wallet] = []
            self._activity_history[wallet].append(activity)

        return activities

    def _calculate_sentiment(self, price_impact: float, side: str) -> float:
        """Calculate sentiment score from trade data."""
        # Positive impact + buying = bullish
        # Negative impact + selling = bearish
        base = 0.5  # Neutral

        if side == "buy":
            if price_impact > 0:
                return min(1.0, base + abs(price_impact) * 2)
            else:
                return max(0.0, base - abs(price_impact))
        else:  # sell
            if price_impact < 0:
                return max(0.0, base - abs(price_impact) * 2)
            else:
                return min(1.0, base + abs(price_impact))

        return base

    def _generate_signals(
        self,
        market: dict,
        activities: list[WhaleActivity],
    ) -> list[WhaleSignal]:
        """Generate trading signals from whale activity."""
        signals = []

        if not activities:
            return signals

        # Aggregate whale activity for this market
        buy_yes_volume = sum(
            a.total_value for a in activities
            if a.action == "buy_yes"
        )
        sell_yes_volume = sum(
            a.total_value for a in activities
            if a.action == "sell_yes"
        )
        buy_no_volume = sum(
            a.total_value for a in activities
            if a.action == "buy_no"
        )
        sell_no_volume = sum(
            a.total_value for a in activities
            if a.action == "sell_no"
        )

        total_volume = buy_yes_volume + sell_yes_volume + buy_no_volume + sell_no_volume
        if total_volume == 0:
            return signals

        # Calculate average win rate (weighted by volume)
        avg_win_rate = sum(
            a.estimated_win_rate * a.total_value for a in activities
        ) / total_volume

        # Determine dominant direction
        net_yes_volume = buy_yes_volume - sell_yes_volume
        net_no_volume = buy_no_volume - sell_no_volume

        # Generate signal if clear direction
        confidence = min(0.99, 0.5 + (abs(net_yes_volume + net_no_volume) / total_volume) * 0.5)

        if net_yes_volume > net_no_volume and net_yes_volume > total_volume * 0.2:
            # Whales are buying YES
            if avg_win_rate >= 0.75:
                reason = f"Whales buying YES ({avg_win_rate:.0%} avg win rate)"
                signal = self._create_signal(
                    market,
                    "buy_yes",
                    confidence,
                    reason,
                    avg_win_rate,
                )
                signals.append(signal)

        elif net_no_volume > net_yes_volume and net_no_volume > total_volume * 0.2:
            # Whales are buying NO
            if avg_win_rate >= 0.75:
                reason = f"Whales buying NO ({avg_win_rate:.0%} avg win rate)"
                signal = self._create_signal(
                    market,
                    "buy_no",
                    confidence,
                    reason,
                    avg_win_rate,
                )
                signals.append(signal)

        return signals

    def _create_signal(
        self,
        market: dict,
        action: str,
        confidence: float,
        reason: str,
        win_rate: float,
    ) -> WhaleSignal:
        """Create a whale signal."""
        # Get the most significant whale for this signal
        top_whale = max(
            self._activity_history.items(),
            key=lambda x: sum(a.total_value for a in x[1]),
            default=("unknown", [])
        )

        wallet = top_whale[0]
        alias = None
        if wallet in self.KNOWN_WHALES:
            alias = self.KNOWN_WHALES[wallet].get("alias")

        return WhaleSignal(
            id=f"signal_{market.get('id')}_{int(datetime.utcnow().timestamp())}",
            whale_address=wallet,
            whale_alias=alias,
            market_id=market.get("id"),
            market_name=market.get("question", "Unknown"),
            action=action,
            confidence=confidence,
            reason=reason,
            estimated_win_rate=win_rate,
            timestamp=datetime.utcnow(),
        )

    def get_top_whales(
        self,
        limit: int = 10,
    ) -> list[dict]:
        """Get top whales by total volume."""
        whale_stats = []

        for wallet, activities in self._activity_history.items():
            total_volume = sum(a.total_value for a in activities)
            win_rate = sum(
                a.estimated_win_rate * a.total_value for a in activities
            ) / total_volume if total_volume > 0 else 0

            is_known = wallet in self.KNOWN_WHALES
            alias = self.KNOWN_WHALES.get(wallet, {}).get("alias") if is_known else None

            whale_stats.append({
                "wallet_address": wallet,
                "alias": alias,
                "total_volume": total_volume,
                "estimated_win_rate": win_rate,
                "trade_count": len(activities),
                "is_known_whale": is_known,
            })

        # Sort by total volume
        whale_stats.sort(key=lambda x: x["total_volume"], reverse=True)

        return whale_stats[:limit]

    async def _cache_whale_activity(self, signals: list[WhaleSignal]):
        """Cache whale activity for quick retrieval."""
        data = [
            {
                "id": s.id,
                "whale_address": s.whale_address,
                "whale_alias": s.whale_alias,
                "market_id": s.market_id,
                "market_name": s.market_name,
                "action": s.action,
                "confidence": s.confidence,
                "reason": s.reason,
                "estimated_win_rate": s.estimated_win_rate,
                "timestamp": s.timestamp.isoformat(),
            }
            for s in signals
        ]

        await cache.cache_whale_activity(data, ttl=60)
        logger.info(f"Cached {len(signals)} whale signals")

    def to_dict(self, signal: WhaleSignal) -> dict:
        """Convert signal to dictionary for API response."""
        return {
            "id": signal.id,
            "whale_address": signal.whale_address,
            "whale_alias": signal.whale_alias,
            "market_id": signal.market_id,
            "market_name": signal.market_name,
            "action": signal.action,
            "confidence": round(signal.confidence, 2),
            "reason": signal.reason,
            "estimated_win_rate": round(signal.estimated_win_rate, 2),
            "timestamp": signal.timestamp.isoformat(),
        }


# Singleton instance
whale_tracker = WhaleTracker()
